from datetime import datetime, timezone


class ThreadRepository:

    def __init__(self, connection):
        self.connection = connection

    async def get_thread(self, thread_id: str):
        cursor = await self.connection.execute(
            """
            SELECT thread_id, user_id, title, created_at, updated_at
            FROM threads
            WHERE thread_id = ?
            """,
            (thread_id,),
        )
        row = await cursor.fetchone()
        await cursor.close()

        if row is None:
            return None
        return {
            "thread_id": row[0],
            "user_id": row[1],
            "title": row[2],
            "created_at": row[3],
            "updated_at": row[4],
        }

    async def get_or_create_thread(self, thread_id: str, user_id: str, title: str):
        now = datetime.now(timezone.utc).isoformat()
        await self.connection.execute(
            """
            INSERT OR IGNORE INTO threads (
                thread_id, user_id, title, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (thread_id, user_id, title, now, now),
        )
        await self.connection.commit()

        thread = await self.get_thread(thread_id)
        return thread

    async def update_thread(self, thread_id: str, user_id: str):
        thread = await self.get_thread(thread_id)
        if thread == None:
            return
        now = datetime.now(timezone.utc).isoformat()
        await self.connection.execute(
            """
            UPDATE threads
            SET updated_at = ?
            WHERE thread_id = ? AND user_id = ?
            """,
            (now, thread_id, user_id),
        )
        await self.connection.commit()

    async def get_user_threads(self, user_id: str):
        cursor = await self.connection.execute(
            """
            SELECT thread_id, user_id, title, created_at, updated_at
            FROM threads
            WHERE user_id = ?
            ORDER BY updated_at DESC
            """,
            (user_id,),
        )

        rows = await cursor.fetchall()
        await cursor.close()
        return [
            {
                "thread_id": row[0],
                "user_id": row[1],
                "title": row[2],
                "created_at": row[3],
                "updated_at": row[4],
            }
            for row in rows
        ]

    async def delete_thread(self, thread_id: str, user_id: str):
        cursor = await self.connection.execute(
            """
            DELETE FROM threads
            WHERE thread_id = ? AND user_id = ?
            """,
            (thread_id, user_id),
        )

        await self.connection.commit()
        deleted = cursor.rowcount > 0
        await cursor.close()
        return deleted
