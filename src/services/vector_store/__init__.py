from src.config import get_settings

from .base import BaseVectorStore, SearchResult
from .chroma_store import ChromaVectorStore


def get_vector_store() -> BaseVectorStore:
    """
    Get a vector store instance.

    Returns:
        Vector store instance
    """
    settings = get_settings()
    return ChromaVectorStore(
        persist_directory=settings.chroma_path,
        collection_name=settings.chroma_collection_name,
    )


__all__ = [
    "BaseVectorStore",
    "SearchResult",
    "ChromaVectorStore",
    "get_vector_store",
]
