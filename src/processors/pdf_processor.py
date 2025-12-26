import io
from pathlib import Path

import fitz  # PyMuPDF

from .base import BaseProcessor


class PDFProcessor(BaseProcessor):
    """Processor for PDF documents using PyMuPDF."""

    @property
    def supported_mimetypes(self) -> list[str]:
        return ["application/pdf"]

    @property
    def supported_extensions(self) -> list[str]:
        return [".pdf"]

    async def extract_text(self, file_path: Path | str) -> str:
        """Extract text from a PDF file."""
        file_path = Path(file_path)
        doc = fitz.open(file_path)
        text_parts = []

        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            if text.strip():
                text_parts.append(f"--- Page {page_num + 1} ---\n{text}")

        doc.close()
        return "\n\n".join(text_parts)

    async def extract_text_from_bytes(self, file_bytes: bytes, filename: str) -> str:
        """Extract text from PDF bytes."""
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text_parts = []

        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            if text.strip():
                text_parts.append(f"--- Page {page_num + 1} ---\n{text}")

        doc.close()
        return "\n\n".join(text_parts)

    async def extract_text_with_ocr(self, file_path: Path | str) -> str:
        """
        Extract text from a PDF using OCR for scanned documents.
        Falls back to regular extraction if OCR is not available.
        """
        try:
            from pdf2image import convert_from_path
            import pytesseract

            file_path = Path(file_path)
            images = convert_from_path(file_path)
            text_parts = []

            for i, image in enumerate(images):
                text = pytesseract.image_to_string(image)
                if text.strip():
                    text_parts.append(f"--- Page {i + 1} (OCR) ---\n{text}")

            return "\n\n".join(text_parts)
        except ImportError:
            # Fall back to regular extraction
            return await self.extract_text(file_path)
        except Exception:
            # Fall back to regular extraction on any OCR error
            return await self.extract_text(file_path)

    async def get_page_count(self, file_path: Path | str) -> int:
        """Get the number of pages in a PDF."""
        file_path = Path(file_path)
        doc = fitz.open(file_path)
        count = len(doc)
        doc.close()
        return count
