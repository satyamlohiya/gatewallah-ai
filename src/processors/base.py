from abc import ABC, abstractmethod
from pathlib import Path
from typing import BinaryIO


class BaseProcessor(ABC):
    """Abstract base class for document processors."""

    @property
    @abstractmethod
    def supported_mimetypes(self) -> list[str]:
        """List of MIME types this processor supports."""
        ...

    @property
    @abstractmethod
    def supported_extensions(self) -> list[str]:
        """List of file extensions this processor supports."""
        ...

    @abstractmethod
    async def extract_text(self, file_path: Path | str) -> str:
        """
        Extract text content from a document.

        Args:
            file_path: Path to the document file

        Returns:
            Extracted text content
        """
        ...

    @abstractmethod
    async def extract_text_from_bytes(self, file_bytes: bytes, filename: str) -> str:
        """
        Extract text content from file bytes.

        Args:
            file_bytes: Raw file bytes
            filename: Original filename (for extension detection)

        Returns:
            Extracted text content
        """
        ...

    def can_process(self, mimetype: str | None = None, extension: str | None = None) -> bool:
        """Check if this processor can handle the given file type."""
        if mimetype and mimetype in self.supported_mimetypes:
            return True
        if extension:
            ext = extension.lower().lstrip(".")
            return ext in [e.lstrip(".") for e in self.supported_extensions]
        return False
