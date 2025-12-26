from pathlib import Path
import io

from pptx import Presentation

from .base import BaseProcessor


class PptxProcessor(BaseProcessor):
    """Processor for Microsoft PowerPoint presentations."""

    @property
    def supported_mimetypes(self) -> list[str]:
        return [
            "application/vnd.openxmlformats-officedocument.presentationml.presentation",
            "application/vnd.ms-powerpoint",
        ]

    @property
    def supported_extensions(self) -> list[str]:
        return [".pptx", ".ppt"]

    async def extract_text(self, file_path: Path | str) -> str:
        """Extract text from a PowerPoint presentation."""
        file_path = Path(file_path)
        prs = Presentation(file_path)
        text_parts = []

        for slide_num, slide in enumerate(prs.slides, 1):
            slide_text = [f"--- Slide {slide_num} ---"]

            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    slide_text.append(shape.text)

                # Extract text from tables
                if shape.has_table:
                    table = shape.table
                    for row in table.rows:
                        row_text = []
                        for cell in row.cells:
                            if cell.text.strip():
                                row_text.append(cell.text.strip())
                        if row_text:
                            slide_text.append(" | ".join(row_text))

            if len(slide_text) > 1:  # More than just the slide header
                text_parts.append("\n".join(slide_text))

        return "\n\n".join(text_parts)

    async def extract_text_from_bytes(self, file_bytes: bytes, filename: str) -> str:
        """Extract text from PowerPoint bytes."""
        prs = Presentation(io.BytesIO(file_bytes))
        text_parts = []

        for slide_num, slide in enumerate(prs.slides, 1):
            slide_text = [f"--- Slide {slide_num} ---"]

            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    slide_text.append(shape.text)

                # Extract text from tables
                if shape.has_table:
                    table = shape.table
                    for row in table.rows:
                        row_text = []
                        for cell in row.cells:
                            if cell.text.strip():
                                row_text.append(cell.text.strip())
                        if row_text:
                            slide_text.append(" | ".join(row_text))

            if len(slide_text) > 1:
                text_parts.append("\n".join(slide_text))

        return "\n\n".join(text_parts)

    async def get_slide_count(self, file_path: Path | str) -> int:
        """Get the number of slides in a presentation."""
        file_path = Path(file_path)
        prs = Presentation(file_path)
        return len(prs.slides)
