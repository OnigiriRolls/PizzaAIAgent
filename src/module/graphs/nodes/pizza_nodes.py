from pydantic_ai import Agent, DeferredToolRequests
from pydantic_ai.messages import ModelMessagesTypeAdapter
from src.module.service.jev_service import JevService
from src.module.graphs.agent_state import AgentState
from src.module.service.pizza_service import validate_and_build_order
from src.module.model.pizza_model import (
    OrderAgentResult,
)


def prepare_message(state: AgentState) -> dict:
    message = state.get("message", "")
    if not isinstance(message, str) or not message.strip():
        return {"route": "other", "message": message}
    return {"message": message.strip()}


def classify_request(agent: Agent):
    async def node(state: AgentState) -> dict:
        history = ModelMessagesTypeAdapter.validate_python(state.get("history", []))
        result = await agent.run(state["message"], message_history=history)
        classification = result.output
        return {
            "route": classification.request_type.value,
        }

    return node


def classify_request_jev(jev_service: JevService):
    async def node(state: AgentState) -> dict:
        history = state.get("history", [])
        result = await jev_service.classify(message=state["message"], history=history)
        print("Jev classification:", result)
        return {"route": result["choice"]}

    return node


def handle_other(state: AgentState) -> dict:
    return {
        "answer": ("Try asking about the menu or try ordering something!"),
    }


def call_menu_agent(agent: Agent):
    async def node(state: AgentState) -> dict:
        history = ModelMessagesTypeAdapter.validate_python(state.get("history", []))
        async with agent:
            result = await agent.run(
                state["message"],
                message_history=history,
            )

        print("\n--- MENU AGENT OUTPUT ---")
        print(result.output)
        print("\n--- TOOL CALLS ---")
        for message in result.new_messages():
            for part in message.parts:
                if part.part_kind == "tool-call":
                    print(f"Tool: {part.tool_name}")
                    print(f"Arguments: {part.args}")
        return {
            "answer": result.output,
            "history": ModelMessagesTypeAdapter.dump_python(
                result.all_messages(), mode="json"
            ),
            "native_history": ModelMessagesTypeAdapter.dump_python(
                result.all_messages(), mode="json"
            ),
        }

    return node


def call_order_agent(agent: Agent):
    async def node(state: AgentState) -> dict:
        history = ModelMessagesTypeAdapter.validate_python(state.get("history", []))
        current_order = state.get("order")
        order_context = ""

        if current_order:
            order_context = (
                "\nCurrent order:\n"
                f"{current_order}\n"
                "Update this order according to the user's request. "
                "Preserve existing items unless the user asks to remove or change them."
            )
        async with agent:
            result = await agent.run(
                state["message"] + order_context,
                message_history=history,
            )
        print("\n--- ORDER AGENT OUTPUT ---")
        print(result.output)
        print("\n--- TOOL CALLS ---")
        for message in result.new_messages():
            for part in message.parts:
                if part.part_kind == "tool-call":
                    print(f"Tool: {part.tool_name}")
                    print(f"Arguments: {part.args}")

        order_result: OrderAgentResult = result.output
        updates = {
            "history": ModelMessagesTypeAdapter.dump_python(
                result.all_messages(), mode="json"
            )
        }
        if order_result.order is not None:
            try:
                validated_order = validate_and_build_order(
                    [item.model_dump() for item in order_result.order.items]
                )
                updates["order"] = validated_order
                updates["answer"] = "Your order has been created/updated successfully."
            except (ValueError, KeyError) as e:
                updates["answer"] = str(e)
        else:
            updates["answer"] = order_result.clarification_question
        return updates

    return node


def format_response(state: AgentState) -> dict:
    return {"answer": str(state.get("answer", "")).strip()}


def call_calculator_agent(agent: Agent):
    async def node(state: AgentState) -> dict:
        print("[MCP] Node started")
        print("[MCP] Agent created")
        # async with agent:
        #     print("[MCP] Agent started")
        #     print("[MCP] User message:", state["message"])
        #     result = await agent.run(state["message"])
        #     print("[MCP] New messages:", result.new_messages())
        #     print("[MCP] Result:", result.output)
        try:
            print("[MCP] Before entering agent context")
            async with agent:
                print("[MCP] Agent context entered")
                result = await agent.run(state["message"])
                print("[MCP] Result:", result.output)
        except Exception as e:
            print("[MCP] ERROR:", repr(e))
            raise

        return {"answer": str(result.output)}

    return node


def call_order_agent_native(agent: Agent):
    async def node(state: AgentState) -> dict:
        history = ModelMessagesTypeAdapter.validate_python(
            state.get("native_history", [])
        )
        current_order = state.get("order")
        order_context = ""
        if current_order:
            order_context = (
                "\nCurrent order:\n"
                f"{current_order}\n"
                "Preserve existing items unless the user asks to remove or change them."
            )

        async with agent:
            result = await agent.run(
                state["message"] + order_context,
                message_history=history,
            )
            
        updated_history = ModelMessagesTypeAdapter.dump_python(
            result.all_messages(),
            mode="json",
        )

        if isinstance(result.output, DeferredToolRequests):
            approvals = []
            for call in result.output.approvals:
                approvals.append(
                    {
                        "tool_call_id": call.tool_call_id,
                        "tool_name": call.tool_name,
                        "args": call.args_as_dict(),
                    }
                )
            return {
                "native_history": updated_history,
                "native_pending_action": {
                    "approvals": approvals,
                },
                "answer": "Your order is ready for review.",
            }

        return {
            "native_history": updated_history,
            "native_pending_action": None,
            "answer": str(result.output),
        }

    return node
