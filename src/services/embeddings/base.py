from abc import ABC, abstractmethod


class BaseEmbeddings(ABC):
    """Abstract base class for embedding providers."""

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Get the model name being used."""
        ...

    @property
    @abstractmethod
    def dimensions(self) -> int:
        """Get the embedding dimensions."""
        ...

    @abstractmethod
    async def embed_text(self, text: str) -> list[float]:
        """
        Generate embedding for a single text.

        Args:
            text: Text to embed

        Returns:
            Embedding vector
        """
        ...

    @abstractmethod
    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """
        Generate embeddings for multiple texts.

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors
        """
        ...

    async def embed_query(self, query: str) -> list[float]:
        """
        Generate embedding for a search query.
        Some models use different embeddings for queries vs documents.

        Args:
            query: Query text to embed

        Returns:
            Embedding vector
        """
        return await self.embed_text(query)

    async def embed_documents(self, documents: list[str]) -> list[list[float]]:
        """
        Generate embeddings for documents.
        Some models use different embeddings for queries vs documents.

        Args:
            documents: List of documents to embed

        Returns:
            List of embedding vectors
        """
        return await self.embed_texts(documents)
