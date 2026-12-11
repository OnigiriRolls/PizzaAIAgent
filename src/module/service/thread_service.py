from src.module.service.async_runner import AsyncRunner
from src.module.repository.thread_repository import ThreadRepository
from src.module.exceptions import ThreadNotFoundError


class ThreadService:
    def __init__(
        self,
        async_runner: AsyncRunner,
        thread_repository: ThreadRepository,
        checkpointer,
    ):
        self.async_runner = async_runner
        self.thread_repository = thread_repository
        self.checkpointer = checkpointer

    async def aget_or_create_thread(
        self,
        thread_id: str,
        user_id: int,
        title: str,
    ):
        thread = await self.thread_repository.get_or_create_thread(
            thread_id=thread_id,
            user_id=str(user_id),
            title=title,
        )
        if thread["user_id"] != str(user_id):
            raise PermissionError(
                "You do not have permission to access this conversation."
            )
        return thread

    async def averify_thread_owner(self, thread_id: str, user_id: int):
        thread = await self.thread_repository.get_thread(thread_id)
        if thread is None:
            raise ThreadNotFoundError("Conversation not found.")
        if thread["user_id"] != str(user_id):
            raise PermissionError(
                "You do not have permission to access this conversation."
            )
        return thread

    async def aupdate_thread(self, thread_id: str, user_id: int):
        await self.thread_repository.update_thread(
            thread_id=thread_id,
            user_id=str(user_id),
        )

    def get_user_threads(self, user_id: int):
        return self.async_runner.run(
            self.thread_repository.get_user_threads(str(user_id))
        )

    def delete_thread(self, thread_id: str, user_id: int):
        return self.async_runner.run(self._delete_thread(thread_id, user_id))

    async def _delete_thread(self, thread_id: str, user_id: int):
        await self.averify_thread_owner(thread_id, user_id)
        await self.checkpointer.adelete_thread(thread_id)

        deleted = await self.thread_repository.delete_thread(
            thread_id=thread_id,
            user_id=str(user_id),
        )
        if not deleted:
            raise ThreadNotFoundError("Conversation not found.")
        return {
            "thread_id": thread_id,
            "deleted": True,
        }
