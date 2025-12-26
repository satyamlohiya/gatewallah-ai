from datetime import datetime

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from src.db.mongodb import MongoDB


class QuestionRepository:
    """Repository for question operations."""

    COLLECTION = "questions"

    def __init__(self, db: AsyncIOMotorDatabase | None = None):
        self._db = db

    @property
    def collection(self):
        db = self._db or MongoDB.get_db()
        return db[self.COLLECTION]

    async def create(
        self,
        question: str,
        question_type: str,
        difficulty: str,
        options: list[str] | None = None,
        correct_answer: str | None = None,
        explanation: str | None = None,
        topic: str | None = None,
        document_id: str | None = None,
        metadata: dict | None = None,
    ) -> str:
        """
        Create a new question.

        Returns:
            Question ID as string
        """
        doc = {
            "question": question,
            "question_type": question_type,
            "difficulty": difficulty,
            "options": options or [],
            "correct_answer": correct_answer,
            "explanation": explanation,
            "topic": topic,
            "document_id": document_id,
            "metadata": metadata or {},
            "created_at": datetime.utcnow(),
        }
        result = await self.collection.insert_one(doc)
        return str(result.inserted_id)

    async def create_batch(self, questions: list[dict]) -> list[str]:
        """
        Create multiple questions.

        Returns:
            List of question IDs
        """
        for q in questions:
            q["created_at"] = datetime.utcnow()

        result = await self.collection.insert_many(questions)
        return [str(id) for id in result.inserted_ids]

    async def get_by_id(self, question_id: str) -> dict | None:
        """Get a question by ID."""
        doc = await self.collection.find_one({"_id": ObjectId(question_id)})
        if doc:
            doc["id"] = str(doc.pop("_id"))
        return doc

    async def list_all(
        self,
        skip: int = 0,
        limit: int = 100,
        question_type: str | None = None,
        difficulty: str | None = None,
        topic: str | None = None,
        document_id: str | None = None,
    ) -> list[dict]:
        """List questions with optional filters."""
        query = {}
        if question_type:
            query["question_type"] = question_type
        if difficulty:
            query["difficulty"] = difficulty
        if topic:
            query["topic"] = {"$regex": topic, "$options": "i"}
        if document_id:
            query["document_id"] = document_id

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

    async def count(
        self,
        question_type: str | None = None,
        difficulty: str | None = None,
        topic: str | None = None,
    ) -> int:
        """Count questions with optional filters."""
        query = {}
        if question_type:
            query["question_type"] = question_type
        if difficulty:
            query["difficulty"] = difficulty
        if topic:
            query["topic"] = {"$regex": topic, "$options": "i"}
        return await self.collection.count_documents(query)

    async def get_by_document(
        self,
        document_id: str,
        skip: int = 0,
        limit: int = 100,
    ) -> list[dict]:
        """Get all questions for a document."""
        cursor = (
            self.collection.find({"document_id": document_id})
            .sort("created_at", -1)
            .skip(skip)
            .limit(limit)
        )

        docs = []
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            docs.append(doc)
        return docs

    async def get_by_topic(
        self,
        topic: str,
        skip: int = 0,
        limit: int = 100,
    ) -> list[dict]:
        """Get all questions for a topic."""
        cursor = (
            self.collection.find({"topic": {"$regex": topic, "$options": "i"}})
            .sort("created_at", -1)
            .skip(skip)
            .limit(limit)
        )

        docs = []
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            docs.append(doc)
        return docs

    async def delete(self, question_id: str) -> bool:
        """Delete a question."""
        result = await self.collection.delete_one({"_id": ObjectId(question_id)})
        return result.deleted_count > 0

    async def delete_by_document(self, document_id: str) -> int:
        """Delete all questions for a document."""
        result = await self.collection.delete_many({"document_id": document_id})
        return result.deleted_count

    async def get_random(
        self,
        count: int = 10,
        question_type: str | None = None,
        difficulty: str | None = None,
        topic: str | None = None,
    ) -> list[dict]:
        """Get random questions."""
        pipeline = []

        # Match stage
        match = {}
        if question_type:
            match["question_type"] = question_type
        if difficulty:
            match["difficulty"] = difficulty
        if topic:
            match["topic"] = {"$regex": topic, "$options": "i"}

        if match:
            pipeline.append({"$match": match})

        # Sample stage
        pipeline.append({"$sample": {"size": count}})

        docs = []
        async for doc in self.collection.aggregate(pipeline):
            doc["id"] = str(doc.pop("_id"))
            docs.append(doc)
        return docs
