from typing import Literal

from src.config import get_settings

from .base import BaseLLM
from .openai_llm import OpenAILLM


def get_llm(provider: Literal["openai", "gemini", "ollama"] | None = None) -> BaseLLM:
    """
    Get an LLM instance based on the provider.

    Args:
        provider: LLM provider to use. If None, uses config setting.

    Returns:
        LLM instance
    """
    settings = get_settings()
    provider = provider or settings.llm_provider

    if provider == "openai":
        return OpenAILLM(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
        )
    elif provider == "gemini":
        raise NotImplementedError("Gemini LLM not yet implemented")
    elif provider == "ollama":
        raise NotImplementedError("Ollama LLM not yet implemented")
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")


__all__ = ["BaseLLM", "OpenAILLM", "get_llm"]
