import uuid
from pathlib import Path

import chromadb
from chromadb.config import Settings as ChromaSettings

from .base import BaseVectorStore, SearchResult


class ChromaVectorStore(BaseVectorStore):
    """ChromaDB vector store implementation."""

    def __init__(
        self,
        persist_directory: str | Path,
        collection_name: str = "documents",
    ):
        """
        Initialize ChromaDB vector store.

        Args:
            persist_directory: Directory to persist the database
            collection_name: Name of the collection
        """
        persist_directory = Path(persist_directory)
        persist_directory.mkdir(parents=True, exist_ok=True)

        self._client = chromadb.PersistentClient(
            path=str(persist_directory),
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._collection = self._client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    async def add_documents(
        self,
        documents: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict] | None = None,
        ids: list[str] | None = None,
    ) -> list[str]:
        """Add documents with their embeddings to ChromaDB."""
        if not documents:
            return []

        # Generate IDs if not provided
        if ids is None:
            ids = [str(uuid.uuid4()) for _ in documents]

        # Ensure metadatas is the right length
        if metadatas is None:
            metadatas = [{} for _ in documents]

        # ChromaDB requires metadata values to be str, int, float, or bool
        sanitized_metadatas = []
        for meta in metadatas:
            sanitized = {}
            for k, v in meta.items():
                if isinstance(v, (str, int, float, bool)):
                    sanitized[k] = v
                elif v is None:
                    continue
                else:
                    sanitized[k] = str(v)
            sanitized_metadatas.append(sanitized)

        self._collection.add(
            documents=documents,
            embeddings=embeddings,
            metadatas=sanitized_metadatas,
            ids=ids,
        )

        return ids

    async def search(
        self,
        query_embedding: list[float],
        k: int = 5,
        filter: dict | None = None,
    ) -> list[SearchResult]:
        """Search for similar documents in ChromaDB."""
        results = self._collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            where=filter,
            include=["documents", "metadatas", "distances"],
        )

        search_results = []
        if results["ids"] and results["ids"][0]:
            for i, doc_id in enumerate(results["ids"][0]):
                # ChromaDB returns distances, convert to similarity scores
                # For cosine distance: similarity = 1 - distance
                distance = results["distances"][0][i] if results["distances"] else 0
                score = 1 - distance

                search_results.append(
                    SearchResult(
                        id=doc_id,
                        content=results["documents"][0][i] if results["documents"] else "",
                        metadata=results["metadatas"][0][i] if results["metadatas"] else {},
                        score=score,
                    )
                )

        return search_results

    async def delete(self, ids: list[str]) -> None:
        """Delete documents by ID from ChromaDB."""
        if ids:
            self._collection.delete(ids=ids)

    async def delete_by_filter(self, filter: dict) -> None:
        """Delete documents matching a filter from ChromaDB."""
        self._collection.delete(where=filter)

    async def get(self, ids: list[str]) -> list[dict]:
        """Get documents by ID from ChromaDB."""
        if not ids:
            return []

        results = self._collection.get(
            ids=ids,
            include=["documents", "metadatas"],
        )

        documents = []
        for i, doc_id in enumerate(results["ids"]):
            documents.append(
                {
                    "id": doc_id,
                    "content": results["documents"][i] if results["documents"] else "",
                    "metadata": results["metadatas"][i] if results["metadatas"] else {},
                }
            )

        return documents

    async def count(self) -> int:
        """Get the total number of documents in the collection."""
        return self._collection.count()

    async def list_all(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict]:
        """List all documents in the collection."""
        results = self._collection.get(
            limit=limit,
            offset=offset,
            include=["documents", "metadatas"],
        )

        documents = []
        for i, doc_id in enumerate(results["ids"]):
            documents.append(
                {
                    "id": doc_id,
                    "content": results["documents"][i] if results["documents"] else "",
                    "metadata": results["metadatas"][i] if results["metadatas"] else {},
                }
            )

        return documents
