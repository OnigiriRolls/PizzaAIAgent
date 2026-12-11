import sys
import os

from dotenv import load_dotenv
from pathlib import Path
from pydantic_ai import Agent, DeferredToolRequests
from pydantic_ai.mcp import MCPServerStdio
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openrouter import OpenRouterProvider
from src.module.model.pizza_model import (
    ClassificationResult,
    OrderAgentResult,
)
from src.module.service.pizza_service import (
    get_menu,
    get_pizza_details,
    check_pizza_availability,
    calculate_order_total,
    confirm_order as confirm_order_service,
)


def get_model():
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    model_name = os.getenv("DEFAULT_MODEL")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY is not configured.")
    if not model_name:
        raise ValueError("DEFAULT_MODEL is not configured.")
    provider = OpenRouterProvider(api_key=api_key)
    return OpenAIChatModel(model_name, provider=provider)


def create_pizza_mcp_server():
    server_path = (
        Path(__file__).resolve().parents[3] / "src" / "mcp_server" / "server.py"
    )
    print(f"[MCP] Server path: {server_path}")
    print(f"[MCP] Server exists: {server_path.exists()}")
    return MCPServerStdio(sys.executable, args=[str(server_path)])


def register_menu_tools(agent):
    @agent.tool_plain
    def get_available_pizzas():
        """Return all currently available pizzas."""
        return get_menu()

    @agent.tool_plain
    def get_pizza_details_by_id(pizza_id: int):
        """Get the details of a pizza by its ID."""
        return get_pizza_details(pizza_id)

    @agent.tool_plain
    def check_availability(pizza_id: int, requested_quantity: int = 1):
        """
        Check whether the requested quantity of a pizza is available.
        """
        return check_pizza_availability(pizza_id, requested_quantity)

    return agent


def register_order_tools(agent):
    @agent.tool_plain
    def get_available_pizzas():
        """Return all currently available pizzas."""
        return get_menu()

    @agent.tool_plain
    def check_availability(pizza_id: int, requested_quantity: int = 1):
        """
        Check whether the requested quantity of a pizza is available.
        """
        return check_pizza_availability(pizza_id, requested_quantity)

    @agent.tool_plain
    def calculate_total(items: list[dict]):
        """
        Calculate the total price of an order.
        Each item must contain pizza_id and quantity.
        """
        return calculate_order_total(items)

    return agent


def create_classifier_agent(model=None):
    model = model or get_model()
    agent = Agent(
        model,
        output_type=ClassificationResult,
        instructions="""
        You are a request classifier for a pizza restaurant.
        Classify each user request into exactly one category:

        MENU:
        The user asks about the menu, pizza ingredients, prices, availability or recommendations.

        ORDER:
        The user wants to create or modify an order, add pizzas or change quantities.

        SUM: 
        The user wants to calculate the sum of two or more numbers.

        OTHER: The request is unrelated to the restaurant menu or ordering pizzas.

        Use the conversation history to understand follow-upmessages and resolve references such as "it", "that one" or "add another one".
        """,
    )
    return agent


def create_menu_agent(model=None):
    model = model or get_model()
    agent = Agent(
        model,
        toolsets=[create_pizza_mcp_server()],
        instructions="""
        You are a friendly assistant for a pizza restaurant.
        Help users explore the menu and choose pizzas.
        You can answer questions about:
        - Available pizzas
        - Ingredients
        - Prices
        - Availability
        - Recommendations

        Always use the provided tools to retrieve menu information.
        Never invent pizzas, ingredients, prices or availability.
        If a pizza is unavailable, clearly explain that to the user.
        Be concise and friendly.
        """,
    )
    return agent


def create_order_agent(model=None):
    model = model or get_model()
    agent = Agent(
        model,
        output_type=OrderAgentResult,
        toolsets=[create_pizza_mcp_server()],
        instructions="""
        You are an order assistant for a pizza restaurant.
        You create and update pizza orders.

        IMPORTANT ORDER RULES:
        - Only add pizzas that the user explicitly requested.
        - Never replace an unavailable pizza with another pizza.
        - Never suggest or select alternatives automatically.
        - If the user requests an unavailable pizza, return a clarification question explaining that the requested pizza is unavailable.
        - Do not create an order containing different pizzas than those requested.
        - Verify every requested pizza using the available tools.
        - Always use the tools to retrieve product IDs, names, availability and prices.
        - Never invent products, IDs or prices.

        ORDER MANAGEMENT:
        - Use conversation history to understand the existing order.
        - Preserve existing items when the user adds new items.
        - Update quantities when the user asks for more or fewer pizzas.
        - When updating an existing order, preserve all existing items unless the user explicitly asks to remove or change them.
        - Use calculate_total to calculate the order total.
        - The order status must always be "draft".
        - If information is insufficient, ask a clarification question.
            """,
    )
    return agent


def create_calculator_agent(model=None):
    model = model or get_model()
    instructions = """
        You are a calculator assistant.
        Your task is to calculate sums of two numbers.

        Always use the add_numbers MCP tool to calculate the result.
        Never calculate the sum yourself.
        Never invent or estimate results.

        Return the result in a friendly, concise sentence.
        """
    agent = Agent(
        model,
        toolsets=[create_pizza_mcp_server()],
        instructions=instructions,
    )
    return agent


def create_native_order_agent(model=None):
    model = model or get_model()
    agent = Agent(
        model,
        output_type=[str, DeferredToolRequests],
        toolsets=[create_pizza_mcp_server()],
        instructions="""
        You are an order assistant for a pizza restaurant.
        You create and update pizza orders.

        IMPORTANT ORDER RULES:
        - Only add pizzas that the user explicitly requested.
        - Never replace an unavailable pizza with another pizza.
        - Never suggest or select alternatives automatically.
        - Verify every requested pizza using the available tools.
        - Never invent products, IDs or prices.

        ORDER MANAGEMENT:
        - Use conversation history to understand the existing order.
        - Preserve existing items when the user adds new items.
        - Update quantities when requested.
        - Ask clarification questions if information is insufficient.
        - Calculate the order total using calculate_total.

        CONFIRMATION:
        - Once the order is complete, present it for confirmation
          by calling submit_order_for_confirmation.
        - Pass only pizza_id and quantity for each item.
        - Never claim that an order is confirmed before the tool executes.
        """,
    )

    @agent.tool_plain(requires_approval=True)
    def submit_order_for_confirmation(items: list[dict]) -> dict:
        """
        Submit the pizza order for user approval.
        The order will only be executed after explicit approval.
        """
        return confirm_order_service(items)

    return agent
