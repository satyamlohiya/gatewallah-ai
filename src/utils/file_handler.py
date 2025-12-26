import hashlib
import shutil
import uuid
from datetime import datetime
from pathlib import Path

from src.config import get_settings
from src.processors import ProcessorFactory


class FileHandler:
    """Handle file uploads and storage."""

    def __init__(self):
        self.settings = get_settings()

    async def save_upload(
        self,
        file_bytes: bytes,
        filename: str,
        subfolder: str | None = None,
    ) -> dict:
        """
        Save an uploaded file.

        Args:
            file_bytes: Raw file bytes
            filename: Original filename
            subfolder: Optional subfolder for organization

        Returns:
            Dict with file info (path, id, size, etc.)
        """
        # Validate file type
        if not ProcessorFactory.is_supported(filename=filename):
            supported = ProcessorFactory.get_supported_extensions()
            raise ValueError(
                f"Unsupported file type. Supported: {', '.join(supported)}"
            )

        # Check file size
        file_size = len(file_bytes)
        if file_size > self.settings.max_file_size_bytes:
            max_mb = self.settings.max_file_size_mb
            raise ValueError(f"File too large. Maximum size: {max_mb}MB")

        # Generate unique ID and filename
        file_id = str(uuid.uuid4())
        ext = Path(filename).suffix
        safe_filename = f"{file_id}{ext}"

        # Determine save path
        upload_path = self.settings.upload_path
        if subfolder:
            upload_path = upload_path / subfolder
            upload_path.mkdir(parents=True, exist_ok=True)

        file_path = upload_path / safe_filename

        # Save file
        file_path.write_bytes(file_bytes)

        # Calculate hash for deduplication
        file_hash = hashlib.sha256(file_bytes).hexdigest()

        return {
            "id": file_id,
            "original_filename": filename,
            "stored_filename": safe_filename,
            "path": str(file_path),
            "size": file_size,
            "hash": file_hash,
            "extension": ext,
            "uploaded_at": datetime.utcnow().isoformat(),
        }

    async def delete_file(self, file_path: str) -> bool:
        """
        Delete a file.

        Args:
            file_path: Path to the file

        Returns:
            True if deleted, False if not found
        """
        path = Path(file_path)
        if path.exists():
            path.unlink()
            return True
        return False

    async def get_file(self, file_path: str) -> bytes | None:
        """
        Get file contents.

        Args:
            file_path: Path to the file

        Returns:
            File bytes or None if not found
        """
        path = Path(file_path)
        if path.exists():
            return path.read_bytes()
        return None

    async def move_to_processed(self, file_path: str) -> str:
        """
        Move a file to the processed directory.

        Args:
            file_path: Path to the file

        Returns:
            New file path
        """
        source = Path(file_path)
        if not source.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        dest_dir = self.settings.processed_path
        dest = dest_dir / source.name

        shutil.move(str(source), str(dest))
        return str(dest)

    async def cleanup_old_files(self, max_age_days: int = 30) -> int:
        """
        Clean up old files from upload directory.

        Args:
            max_age_days: Maximum age of files to keep

        Returns:
            Number of files deleted
        """
        from datetime import timedelta

        cutoff = datetime.utcnow() - timedelta(days=max_age_days)
        deleted = 0

        for file_path in self.settings.upload_path.iterdir():
            if file_path.is_file():
                mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                if mtime < cutoff:
                    file_path.unlink()
                    deleted += 1

        return deleted

    def get_storage_stats(self) -> dict:
        """Get storage statistics."""
        upload_size = sum(
            f.stat().st_size
            for f in self.settings.upload_path.iterdir()
            if f.is_file()
        )
        processed_size = sum(
            f.stat().st_size
            for f in self.settings.processed_path.iterdir()
            if f.is_file()
        )

        return {
            "upload_dir": str(self.settings.upload_path),
            "upload_size_bytes": upload_size,
            "upload_file_count": sum(
                1 for f in self.settings.upload_path.iterdir() if f.is_file()
            ),
            "processed_dir": str(self.settings.processed_path),
            "processed_size_bytes": processed_size,
            "processed_file_count": sum(
                1 for f in self.settings.processed_path.iterdir() if f.is_file()
            ),
        }
