from datetime import datetime
from typing import Literal

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from src.db.mongodb import MongoDB


class DocumentRepository:
    """Repository for document operations."""

    COLLECTION = "documents"

    def __init__(self, db: AsyncIOMotorDatabase | None = None):
        self._db = db

    @property
    def collection(self):
        db = self._db or MongoDB.get_db()
        return db[self.COLLECTION]

    async def create(
        self,
        filename: str,
        file_path: str,
        file_size: int,
        file_hash: str,
        file_type: str,
        metadata: dict | None = None,
    ) -> str:
        """
        Create a new document record.

        Returns:
            Document ID as string
        """
        doc = {
            "filename": filename,
            "file_path": file_path,
            "file_size": file_size,
            "file_hash": file_hash,
            "file_type": file_type,
            "metadata": metadata or {},
            "status": "pending",
            "chunk_count": 0,
            "error": None,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "processed_at": None,
        }
        result = await self.collection.insert_one(doc)
        return str(result.inserted_id)

    async def get_by_id(self, document_id: str) -> dict | None:
        """Get a document by ID."""
        doc = await self.collection.find_one({"_id": ObjectId(document_id)})
        if doc:
            doc["id"] = str(doc.pop("_id"))
        return doc

    async def get_by_hash(self, file_hash: str) -> dict | None:
        """Get a document by file hash (for deduplication)."""
        doc = await self.collection.find_one({"file_hash": file_hash})
        if doc:
            doc["id"] = str(doc.pop("_id"))
        return doc

    async def list_all(
        self,
        skip: int = 0,
        limit: int = 100,
        status: str | None = None,
    ) -> list[dict]:
        """List all documents."""
        query = {}
        if status:
            query["status"] = status

        cursor = (
            self.collection.find(query)
            .sort("created_at", -1)
            .skip(skip)
            .limit(limit)
        )

        docs = []
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            docs.append(doc)
        return docs

    async def count(self, status: str | None = None) -> int:
        """Count documents."""
        query = {}
        if status:
            query["status"] = status
        return await self.collection.count_documents(query)

    async def update_status(
        self,
        document_id: str,
        status: Literal["pending", "processing", "completed", "failed"],
        error: str | None = None,
        chunk_count: int | None = None,
    ) -> bool:
        """Update document status."""
        update = {
            "$set": {
                "status": status,
                "updated_at": datetime.utcnow(),
            }
        }

        if error is not None:
            update["$set"]["error"] = error

        if chunk_count is not None:
            update["$set"]["chunk_count"] = chunk_count

        if status == "completed":
            update["$set"]["processed_at"] = datetime.utcnow()

        result = await self.collection.update_one(
            {"_id": ObjectId(document_id)},
            update,
        )
        return result.modified_count > 0

    async def update_metadata(
        self,
        document_id: str,
        metadata: dict,
    ) -> bool:
        """Update document metadata."""
        result = await self.collection.update_one(
            {"_id": ObjectId(document_id)},
            {
                "$set": {
                    "metadata": metadata,
                    "updated_at": datetime.utcnow(),
                }
            },
        )
        return result.modified_count > 0

    async def delete(self, document_id: str) -> bool:
        """Delete a document."""
        result = await self.collection.delete_one({"_id": ObjectId(document_id)})
        return result.deleted_count > 0

    async def search(
        self,
        query: str,
        skip: int = 0,
        limit: int = 20,
    ) -> list[dict]:
        """Search documents by filename or metadata."""
        filter_query = {
            "$or": [
                {"filename": {"$regex": query, "$options": "i"}},
                {"metadata.title": {"$regex": query, "$options": "i"}},
                {"metadata.subject": {"$regex": query, "$options": "i"}},
            ]
        }

        cursor = (
            self.collection.find(filter_query)
            .sort("created_at", -1)
            .skip(skip)
            .limit(limit)
        )

        docs = []
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            docs.append(doc)
        return docs
