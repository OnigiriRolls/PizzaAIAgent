from pydantic_ai import DeferredToolResults, ModelMessagesTypeAdapter
from src.module.service.jev_service import JevService
from src.module.service.thread_service import ThreadService
from src.module.agent.pizza_agent import (
    create_classifier_agent,
    create_menu_agent,
    create_order_agent,
    create_calculator_agent,
    create_native_order_agent,
)
from src.module.graphs.pizza_graph import create_graph


class PizzaGraphService:
    def __init__(
        self,
        async_runner,
        checkpointer,
        thread_service: ThreadService,
        classifier_agent=None,
        menu_agent=None,
        order_agent=None,
        calculator_agent=None,
        native_order_agent=None,
        jev_service=None,
    ):
        self.async_runner = async_runner
        self.thread_service = thread_service

        self.classifier_agent = classifier_agent or create_classifier_agent()
        self.menu_agent = menu_agent or create_menu_agent()
        self.order_agent = order_agent or create_order_agent()
        self.calculator_agent = calculator_agent or create_calculator_agent()
        self.native_order_agent = native_order_agent or create_native_order_agent()
        self.jev_service = jev_service or JevService()

        self.graph = create_graph(
            classifier_agent=self.classifier_agent,
            menu_agent=self.menu_agent,
            order_agent=self.order_agent,
            calculator_agent=self.calculator_agent,
            native_order_agent=self.native_order_agent,
            jev_service=self.jev_service,
            checkpointer=checkpointer,
        )

    def process_message(
        self,
        user_id: int,
        thread_id: str,
        message: str,
        use_native_approval: bool = False,
    ) -> dict:
        return self.async_runner.run(
            self._process_message_async(
                user_id, thread_id, message, use_native_approval
            ),
            timeout=120,
        )

    async def _process_message_async(
        self,
        user_id: int,
        thread_id: str,
        message: str,
        use_native_approval: bool = False,
    ) -> dict:
        await self.thread_service.aget_or_create_thread(
            thread_id=thread_id,
            user_id=user_id,
            title=message.strip()[:50],
        )
        config = {
            "configurable": {
                "thread_id": thread_id,
                "user_id": user_id,
            }
        }
        previous_snapshot = await self.graph.aget_state(config)
        previous_order = (
            previous_snapshot.values.get("order") if previous_snapshot.values else None
        )

        result = await self.graph.ainvoke(
            {
                "message": message.strip(),
                "use_native_approval": use_native_approval,
            },
            config=config,
        )

        new_order = result.get("order")
        order_updated = new_order is not None and new_order != previous_order
        native_pending_action = result.get("native_pending_action")
        # snapshot = self.graph.get_state(config)
        # print(snapshot.values)
        # print(self.graph.get("history", ""))
        # print(self.graph.get_graph().draw_mermaid())
        await self.thread_service.aupdate_thread(
            thread_id=thread_id,
            user_id=user_id,
        )

        return {
            "thread_id": thread_id,
            "answer": result.get("answer", ""),
            "order": new_order,
            "order_updated": order_updated,
            "native_pending_action": native_pending_action,
        }

    async def _validate_native_confirmation(
        self,
        user_id: int,
        thread_id: str,
        tool_call_id: str,
    ) -> dict:
        await self.thread_service.averify_thread_owner(
            thread_id=thread_id,
            user_id=user_id,
        )
        config = {
            "configurable": {
                "thread_id": thread_id,
                "user_id": user_id,
            }
        }
        snapshot = await self.graph.aget_state(config)
        state = snapshot.values
        if not state:
            raise ValueError("Conversation not found.")
        pending_action = state.get("native_pending_action")
        if not pending_action:
            raise ValueError("There is no pending approval.")
        approval_ids = [
            approval["tool_call_id"] for approval in pending_action.get("approvals", [])
        ]
        if tool_call_id not in approval_ids:
            raise ValueError("Invalid or expired approval request.")

        return config

    def process_native_confirmation(
        self,
        user_id: int,
        thread_id: str,
        tool_call_id: str,
        decision: str,
    ) -> dict:
        return self.async_runner.run(
            self._process_native_confirmation_async(
                user_id,
                thread_id,
                tool_call_id,
                decision,
            ),
            timeout=120,
        )

    async def _process_native_confirmation_async(
        self,
        user_id: int,
        thread_id: str,
        tool_call_id: str,
        decision: str,
    ) -> dict:
        config = await self._validate_native_confirmation(
            user_id,
            thread_id,
            tool_call_id,
        )

        return await self._resume_native_agent(
            config,
            tool_call_id,
            decision,
        )

    async def _resume_native_agent(
        self,
        config: dict,
        tool_call_id: str,
        decision: str,
    ) -> dict:
        snapshot = await self.graph.aget_state(config)
        state = snapshot.values

        history = ModelMessagesTypeAdapter.validate_python(
            state.get("native_history", [])
        )
        deferred_results = DeferredToolResults(
            approvals={
                tool_call_id: decision == "approve",
            }
        )

        async with self.native_order_agent:
            result = await self.native_order_agent.run(
                message_history=history,
                deferred_tool_results=deferred_results,
            )

        updated_history = ModelMessagesTypeAdapter.dump_python(
            result.all_messages(),
            mode="json",
        )
        answer = str(result.output)
        await self.graph.aupdate_state(
            config,
            {
                "native_history": updated_history,
                "native_pending_action": None,
                "answer": answer,
            },
        )

        return {
            "thread_id": config["configurable"]["thread_id"],
            "answer": answer,
            "decision": decision,
        }
