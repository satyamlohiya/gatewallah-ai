from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class SearchResult:
    """A single search result from the vector store."""

    id: str
    content: str
    metadata: dict
    score: float


class BaseVectorStore(ABC):
    """Abstract base class for vector store providers."""

    @abstractmethod
    async def add_documents(
        self,
        documents: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict] | None = None,
        ids: list[str] | None = None,
    ) -> list[str]:
        """
        Add documents with their embeddings to the store.

        Args:
            documents: List of document texts
            embeddings: List of embedding vectors
            metadatas: Optional list of metadata dicts
            ids: Optional list of document IDs

        Returns:
            List of document IDs
        """
        ...

    @abstractmethod
    async def search(
        self,
        query_embedding: list[float],
        k: int = 5,
        filter: dict | None = None,
    ) -> list[SearchResult]:
        """
        Search for similar documents.

        Args:
            query_embedding: Query embedding vector
            k: Number of results to return
            filter: Optional metadata filter

        Returns:
            List of search results
        """
        ...

    @abstractmethod
    async def delete(self, ids: list[str]) -> None:
        """
        Delete documents by ID.

        Args:
            ids: List of document IDs to delete
        """
        ...

    @abstractmethod
    async def get(self, ids: list[str]) -> list[dict]:
        """
        Get documents by ID.

        Args:
            ids: List of document IDs

        Returns:
            List of documents with their content and metadata
        """
        ...

    @abstractmethod
    async def count(self) -> int:
        """Get the total number of documents in the store."""
        ...

    async def search_by_text(
        self,
        query: str,
        embed_fn,
        k: int = 5,
        filter: dict | None = None,
    ) -> list[SearchResult]:
        """
        Search for similar documents using text query.

        Args:
            query: Query text
            embed_fn: Async function to generate embeddings
            k: Number of results to return
            filter: Optional metadata filter

        Returns:
            List of search results
        """
        query_embedding = await embed_fn(query)
        return await self.search(query_embedding, k=k, filter=filter)
