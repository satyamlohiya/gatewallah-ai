from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from src.config import get_settings


class MongoDB:
    """MongoDB connection manager."""

    _client: AsyncIOMotorClient | None = None
    _db: AsyncIOMotorDatabase | None = None

    @classmethod
    async def connect(cls) -> None:
        """Connect to MongoDB."""
        if cls._client is None:
            settings = get_settings()
            cls._client = AsyncIOMotorClient(settings.mongodb_url)
            cls._db = cls._client[settings.mongodb_db]

            # Verify connection
            await cls._client.admin.command("ping")

    @classmethod
    async def disconnect(cls) -> None:
        """Disconnect from MongoDB."""
        if cls._client is not None:
            cls._client.close()
            cls._client = None
            cls._db = None

    @classmethod
    def get_db(cls) -> AsyncIOMotorDatabase:
        """Get the database instance."""
        if cls._db is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        return cls._db

    @classmethod
    def get_collection(cls, name: str):
        """Get a collection by name."""
        return cls.get_db()[name]


async def get_database() -> AsyncIOMotorDatabase:
    """Dependency for getting database instance."""
    if MongoDB._db is None:
        await MongoDB.connect()
    return MongoDB.get_db()
