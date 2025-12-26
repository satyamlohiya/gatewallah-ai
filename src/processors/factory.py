from pathlib import Path

from .base import BaseProcessor
from .pdf_processor import PDFProcessor
from .image_processor import ImageProcessor
from .docx_processor import DocxProcessor
from .pptx_processor import PptxProcessor


class ProcessorFactory:
    """Factory for creating document processors based on file type."""

    _processors: list[BaseProcessor] = [
        PDFProcessor(),
        ImageProcessor(),
        DocxProcessor(),
        PptxProcessor(),
    ]

    @classmethod
    def get_processor(
        cls,
        mimetype: str | None = None,
        extension: str | None = None,
        filename: str | None = None,
    ) -> BaseProcessor:
        """
        Get the appropriate processor for a file.

        Args:
            mimetype: MIME type of the file
            extension: File extension (with or without dot)
            filename: Filename (extension will be extracted)

        Returns:
            Appropriate processor for the file type

        Raises:
            ValueError: If no processor supports the file type
        """
        # Extract extension from filename if provided
        if filename and not extension:
            extension = Path(filename).suffix

        for processor in cls._processors:
            if processor.can_process(mimetype=mimetype, extension=extension):
                return processor

        supported = cls.get_supported_extensions()
        raise ValueError(
            f"Unsupported file type. Supported extensions: {', '.join(supported)}"
        )

    @classmethod
    def get_supported_extensions(cls) -> list[str]:
        """Get all supported file extensions."""
        extensions = []
        for processor in cls._processors:
            extensions.extend(processor.supported_extensions)
        return sorted(set(extensions))

    @classmethod
    def get_supported_mimetypes(cls) -> list[str]:
        """Get all supported MIME types."""
        mimetypes = []
        for processor in cls._processors:
            mimetypes.extend(processor.supported_mimetypes)
        return sorted(set(mimetypes))

    @classmethod
    def is_supported(
        cls,
        mimetype: str | None = None,
        extension: str | None = None,
        filename: str | None = None,
    ) -> bool:
        """Check if a file type is supported."""
        try:
            cls.get_processor(mimetype=mimetype, extension=extension, filename=filename)
            return True
        except ValueError:
            return False

    @classmethod
    def register_processor(cls, processor: BaseProcessor) -> None:
        """Register a custom processor."""
        cls._processors.append(processor)
