import pytest
import unittest
from pydantic_ai.models.test import TestModel
from src.module.graphs.pizza_graph import create_graph
from src.module.agent.pizza_agent import (
    create_classifier_agent,
    create_menu_agent,
    create_order_agent,
)
from src.module.service.pizza_graph_service import PizzaGraphService


def create_test_service(
    classifier_output="other",
    menu_response="Here is our pizza menu.",
):
    classifier = create_classifier_agent(
        model=TestModel(custom_output_args={"request_type": classifier_output})
    )
    menu = create_menu_agent(
        model=TestModel(
            call_tools=[],
            custom_output_text=menu_response,
        )
    )
    order = create_order_agent(
        model=TestModel(
            call_tools=[],
            custom_output_args={
                "order": {
                    "items": [
                        {
                            "pizza_id": 1,
                            "pizza_name": "Margherita",
                            "quantity": 2,
                            "unit_price": 28.0,
                        }
                    ],
                    "total_price": 56.0,
                    "status": "draft",
                }
            },
        )
    )

    return PizzaGraphService(
        classifier_agent=classifier,
        menu_agent=menu,
        order_agent=order,
    )


def test_conversation_context_isolation():
    service = create_test_service(classifier_output="order")
    result_a = service.process_message(
        user_id=7,
        thread_id="thread-A",
        message="I want to order two Margherita pizzas.",
    )
    result_b = service.process_message(
        user_id=7,
        thread_id="thread-B",
        message="I want to order two Margherita pizzas.",
    )

    config_a = {"configurable": {"thread_id": "thread-A"}}
    config_b = {"configurable": {"thread_id": "thread-B"}}
    state_a = service.graph.get_state(config_a).values
    state_b = service.graph.get_state(config_b).values

    assert state_a["order"]["total_price"] == 56.0
    assert state_b["order"]["total_price"] == 56.0
    assert state_a["history"] is not state_b["history"]
    assert result_a["thread_id"] == "thread-A"
    assert result_b["thread_id"] == "thread-B"


def test_thread_ownership():
    service = create_test_service()
    service.process_message(user_id=7, thread_id="private-thread", message="Hello!")
    result = service.process_message(
        user_id=7, thread_id="private-thread", message="Tell me about your menu."
    )
    assert result["thread_id"] == "private-thread"
    with pytest.raises(PermissionError):
        service.process_message(
            user_id=8,
            thread_id="private-thread",
            message="Show me the previous conversation.",
        )


def test_graph_routes_to_menu_agent():
    service = create_test_service(
        classifier_output="menu", menu_response="We have Margherita and Pepperoni."
    )
    result = service.process_message(
        user_id=7, thread_id="menu-thread", message="What pizzas do you have?"
    )
    state = service.graph.get_state(
        {"configurable": {"thread_id": "menu-thread"}}
    ).values

    assert result["answer"] == ("We have Margherita and Pepperoni.")
    assert state["route"] == "menu"


def test_graph_routes_to_other_node():
    service = create_test_service(classifier_output="other")
    result = service.process_message(
        user_id=7, thread_id="other-thread", message="Can you help me with Java?"
    )
    state = service.graph.get_state(
        {"configurable": {"thread_id": "other-thread"}}
    ).values

    assert result["answer"] == ("Try asking about the menu or try ordering something!")
    assert state["route"] == "other"


def test_graph_routes_to_order_agent():
    service = create_test_service(classifier_output="order")
    result = service.process_message(
        user_id=7,
        thread_id="order-thread",
        message="I want to order two Margherita pizzas.",
    )
    state = service.graph.get_state(
        {"configurable": {"thread_id": "order-thread"}}
    ).values

    assert result["thread_id"] == "order-thread"
    assert result["order"] is not None
    assert state["route"] == "order"
    assert state["order"]["items"] == [
        {
            "pizza_id": 1,
            "pizza_name": "Margherita",
            "quantity": 2,
            "unit_price": 28.0,
        }
    ]
    assert state["order"]["total_price"] == 56.0
    assert state["order"]["status"] == "draft"
    assert state["answer"] == ("Your order has been created/updated successfully.")


def test_conversations_are_isolated_by_thread_id():
    graph = create_graph(
        classifier_agent=None,
        menu_agent=None,
        order_agent=None,
        calculator_agent=None,
        native_order_agent=None,
        jev_service=None,
    )
    graph.update_state(
        {"configurable": {"thread_id": "thread-1"}},
        {"message": "I want a Margherita pizza"},
    )
    graph.update_state(
        {"configurable": {"thread_id": "thread-2"}},
        {"message": "I want a Pepperoni pizza"},
    )
    first_state = graph.get_state({"configurable": {"thread_id": "thread-1"}}).values
    second_state = graph.get_state({"configurable": {"thread_id": "thread-2"}}).values

    assert first_state["message"] == "I want a Margherita pizza"
    assert second_state["message"] == "I want a Pepperoni pizza"


if __name__ == "__main__":
    unittest.main()
