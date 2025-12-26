import asyncio
from pathlib import Path

from src.workers.celery_app import celery_app
from src.processors import ProcessorFactory
from src.utils.text_splitter import TextSplitter


@celery_app.task(bind=True, name="process_document")
def process_document(self, file_path: str, document_id: str, metadata: dict | None = None):
    """
    Process a document: extract text and prepare for embedding.

    Args:
        file_path: Path to the uploaded file
        document_id: Document ID in the database
        metadata: Optional metadata to include

    Returns:
        Dict with processing results
    """
    return asyncio.get_event_loop().run_until_complete(
        _process_document_async(file_path, document_id, metadata)
    )


async def _process_document_async(
    file_path: str, document_id: str, metadata: dict | None = None
) -> dict:
    """Async implementation of document processing."""
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    # Get appropriate processor
    processor = ProcessorFactory.get_processor(filename=path.name)

    # Extract text
    text = await processor.extract_text(path)

    if not text.strip():
        # Try OCR for PDFs
        if hasattr(processor, "extract_text_with_ocr"):
            text = await processor.extract_text_with_ocr(path)

    # Split into chunks
    splitter = TextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_text(text)

    return {
        "document_id": document_id,
        "file_path": file_path,
        "text_length": len(text),
        "chunk_count": len(chunks),
        "chunks": chunks,
        "metadata": metadata or {},
    }


@celery_app.task(bind=True, name="process_document_batch")
def process_document_batch(self, file_paths: list[str], document_ids: list[str]):
    """
    Process multiple documents in batch.

    Args:
        file_paths: List of file paths
        document_ids: List of document IDs

    Returns:
        List of processing results
    """
    results = []
    for file_path, doc_id in zip(file_paths, document_ids):
        try:
            result = process_document(file_path, doc_id)
            results.append(result)
        except Exception as e:
            results.append({
                "document_id": doc_id,
                "file_path": file_path,
                "error": str(e),
            })
    return results
