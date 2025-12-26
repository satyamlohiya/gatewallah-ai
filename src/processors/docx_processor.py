from pathlib import Path
import io

from docx import Document

from .base import BaseProcessor


class DocxProcessor(BaseProcessor):
    """Processor for Microsoft Word documents."""

    @property
    def supported_mimetypes(self) -> list[str]:
        return [
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "application/msword",
        ]

    @property
    def supported_extensions(self) -> list[str]:
        return [".docx", ".doc"]

    async def extract_text(self, file_path: Path | str) -> str:
        """Extract text from a Word document."""
        file_path = Path(file_path)
        doc = Document(file_path)
        text_parts = []

        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)

        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = []
                for cell in row.cells:
                    if cell.text.strip():
                        row_text.append(cell.text.strip())
                if row_text:
                    text_parts.append(" | ".join(row_text))

        return "\n\n".join(text_parts)

    async def extract_text_from_bytes(self, file_bytes: bytes, filename: str) -> str:
        """Extract text from Word document bytes."""
        doc = Document(io.BytesIO(file_bytes))
        text_parts = []

        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)

        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = []
                for cell in row.cells:
                    if cell.text.strip():
                        row_text.append(cell.text.strip())
                if row_text:
                    text_parts.append(" | ".join(row_text))

        return "\n\n".join(text_parts)
