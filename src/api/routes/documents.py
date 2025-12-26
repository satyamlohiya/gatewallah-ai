from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from src.db import DocumentRepository
from src.models.schemas import (
    DocumentListResponse,
    DocumentResponse,
    DocumentStatusResponse,
    DocumentUploadResponse,
)
from src.processors import ProcessorFactory
from src.utils import FileHandler
from src.workers.tasks.document_tasks import process_document
from src.workers.tasks.embedding_tasks import generate_embeddings

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    title: str = Form(None),
    subject: str = Form(None),
    tags: str = Form(None),  # Comma-separated tags
):
    """
    Upload a document for processing.

    The document will be processed asynchronously:
    1. Text extraction (with OCR if needed)
    2. Chunking
    3. Embedding generation
    4. Storage in vector database
    """
    # Validate file type
    if not ProcessorFactory.is_supported(filename=file.filename):
        supported = ProcessorFactory.get_supported_extensions()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type. Supported: {', '.join(supported)}",
        )

    # Read file content
    file_bytes = await file.read()

    # Save file
    file_handler = FileHandler()
    try:
        file_info = await file_handler.save_upload(file_bytes, file.filename)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    # Prepare metadata
    metadata = {}
    if title:
        metadata["title"] = title
    if subject:
        metadata["subject"] = subject
    if tags:
        metadata["tags"] = [t.strip() for t in tags.split(",")]

    # Create database record
    doc_repo = DocumentRepository()
    document_id = await doc_repo.create(
        filename=file.filename,
        file_path=file_info["path"],
        file_size=file_info["size"],
        file_hash=file_info["hash"],
        file_type=file_info["extension"],
        metadata=metadata,
    )

    # Queue processing task
    process_document.delay(
        file_path=file_info["path"],
        document_id=document_id,
        metadata=metadata,
    )

    return DocumentUploadResponse(
        id=document_id,
        filename=file.filename,
        file_size=file_info["size"],
        status="pending",
        message="Document uploaded successfully. Processing started.",
    )


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    skip: int = 0,
    limit: int = 20,
    status: str = None,
):
    """List all documents."""
    doc_repo = DocumentRepository()
    documents = await doc_repo.list_all(skip=skip, limit=limit, status=status)
    total = await doc_repo.count(status=status)

    return DocumentListResponse(
        documents=[DocumentResponse(**doc) for doc in documents],
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str):
    """Get a specific document."""
    doc_repo = DocumentRepository()
    doc = await doc_repo.get_by_id(document_id)

    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    return DocumentResponse(**doc)


@router.get("/{document_id}/status", response_model=DocumentStatusResponse)
async def get_document_status(document_id: str):
    """Get document processing status."""
    doc_repo = DocumentRepository()
    doc = await doc_repo.get_by_id(document_id)

    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    return DocumentStatusResponse(
        id=doc["id"],
        status=doc["status"],
        chunk_count=doc["chunk_count"],
        error=doc.get("error"),
    )


@router.delete("/{document_id}")
async def delete_document(document_id: str):
    """Delete a document and its embeddings."""
    doc_repo = DocumentRepository()
    doc = await doc_repo.get_by_id(document_id)

    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    # Delete file
    file_handler = FileHandler()
    await file_handler.delete_file(doc["file_path"])

    # Delete embeddings from vector store
    from src.services.vector_store import get_vector_store

    vector_store = get_vector_store()
    await vector_store.delete_by_filter({"document_id": document_id})

    # Delete database record
    await doc_repo.delete(document_id)

    return {"message": "Document deleted successfully"}


@router.post("/{document_id}/reprocess")
async def reprocess_document(document_id: str):
    """Reprocess a document."""
    doc_repo = DocumentRepository()
    doc = await doc_repo.get_by_id(document_id)

    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    # Delete existing embeddings
    from src.services.vector_store import get_vector_store

    vector_store = get_vector_store()
    await vector_store.delete_by_filter({"document_id": document_id})

    # Update status
    await doc_repo.update_status(document_id, "pending")

    # Queue processing task
    process_document.delay(
        file_path=doc["file_path"],
        document_id=document_id,
        metadata=doc.get("metadata", {}),
    )

    return {"message": "Document reprocessing started"}
