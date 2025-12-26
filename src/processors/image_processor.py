from pathlib import Path

from PIL import Image
import pytesseract

from .base import BaseProcessor


class ImageProcessor(BaseProcessor):
    """Processor for image files using OCR."""

    @property
    def supported_mimetypes(self) -> list[str]:
        return [
            "image/jpeg",
            "image/png",
            "image/gif",
            "image/bmp",
            "image/tiff",
            "image/webp",
        ]

    @property
    def supported_extensions(self) -> list[str]:
        return [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".tif", ".webp"]

    async def extract_text(self, file_path: Path | str) -> str:
        """Extract text from an image using OCR."""
        file_path = Path(file_path)
        image = Image.open(file_path)
        text = pytesseract.image_to_string(image)
        return text.strip()

    async def extract_text_from_bytes(self, file_bytes: bytes, filename: str) -> str:
        """Extract text from image bytes using OCR."""
        import io

        image = Image.open(io.BytesIO(file_bytes))
        text = pytesseract.image_to_string(image)
        return text.strip()

    async def preprocess_and_extract(self, file_path: Path | str) -> str:
        """
        Preprocess image for better OCR results and extract text.
        Applies grayscale conversion and contrast enhancement.
        """
        from PIL import ImageEnhance, ImageFilter

        file_path = Path(file_path)
        image = Image.open(file_path)

        # Convert to grayscale
        if image.mode != "L":
            image = image.convert("L")

        # Enhance contrast
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(2.0)

        # Apply slight sharpening
        image = image.filter(ImageFilter.SHARPEN)

        text = pytesseract.image_to_string(image)
        return text.strip()
