from typing import Literal

from src.config import get_settings

from .base import BaseEmbeddings
from .openai_embeddings import OpenAIEmbeddings


def get_embeddings(
    provider: Literal["openai", "sentence_transformers"] | None = None
) -> BaseEmbeddings:
    """
    Get an embeddings instance based on the provider.

    Args:
        provider: Embeddings provider to use. If None, uses config setting.

    Returns:
        Embeddings instance
    """
    settings = get_settings()
    provider = provider or settings.embedding_provider

    if provider == "openai":
        return OpenAIEmbeddings(
            api_key=settings.openai_api_key,
            model=settings.embedding_model,
        )
    elif provider == "sentence_transformers":
        raise NotImplementedError("Sentence Transformers not yet implemented")
    else:
        raise ValueError(f"Unknown embeddings provider: {provider}")


__all__ = ["BaseEmbeddings", "OpenAIEmbeddings", "get_embeddings"]
