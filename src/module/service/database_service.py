import aiosqlite
from pathlib import Path
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver


class DatabaseService:

    def __init__(self):
        self.connection = None
        self.checkpointer = None

    async def initialize(self):
        project_root = Path(__file__).resolve().parents[3]
        database_dir = project_root / "data"
        database_dir.mkdir(exist_ok=True)
        database_path = database_dir / "pizza_agent.db"

        self.connection = await aiosqlite.connect(database_path)
        self.checkpointer = AsyncSqliteSaver(self.connection)
        await self.checkpointer.setup()
        await self._create_tables()
        print(f"[DATABASE] Connected to: {database_path}")

    async def _create_tables(self):
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS threads (
                thread_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                title TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        await self.connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_threads_user_id
            ON threads(user_id)
        """)
        await self.connection.commit()

    async def close(self):
        if self.connection is not None:
            await self.connection.close()
            self.connection = None
