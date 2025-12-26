import asyncio

from src.workers.celery_app import celery_app
from src.services.embeddings import get_embeddings
from src.services.vector_store import get_vector_store


@celery_app.task(bind=True, name="generate_embeddings")
def generate_embeddings(
    self,
    chunks: list[str],
    document_id: str,
    metadata: dict | None = None,
):
    """
    Generate embeddings for text chunks and store in vector database.

    Args:
        chunks: List of text chunks
        document_id: Document ID for metadata
        metadata: Additional metadata to store

    Returns:
        Dict with embedding results
    """
    return asyncio.get_event_loop().run_until_complete(
        _generate_embeddings_async(chunks, document_id, metadata)
    )


async def _generate_embeddings_async(
    chunks: list[str],
    document_id: str,
    metadata: dict | None = None,
) -> dict:
    """Async implementation of embedding generation."""
    if not chunks:
        return {
            "document_id": document_id,
            "chunk_count": 0,
            "stored_ids": [],
        }

    # Get services
    embeddings = get_embeddings()
    vector_store = get_vector_store()

    # Generate embeddings
    embedding_vectors = await embeddings.embed_documents(chunks)

    # Prepare metadata for each chunk
    base_metadata = metadata or {}
    chunk_metadatas = []
    for i, chunk in enumerate(chunks):
        chunk_meta = {
            **base_metadata,
            "document_id": document_id,
            "chunk_index": i,
            "chunk_count": len(chunks),
        }
        chunk_metadatas.append(chunk_meta)

    # Store in vector database
    stored_ids = await vector_store.add_documents(
        documents=chunks,
        embeddings=embedding_vectors,
        metadatas=chunk_metadatas,
    )

    return {
        "document_id": document_id,
        "chunk_count": len(chunks),
        "stored_ids": stored_ids,
    }


@celery_app.task(bind=True, name="delete_document_embeddings")
def delete_document_embeddings(self, document_id: str):
    """
    Delete all embeddings for a document.

    Args:
        document_id: Document ID to delete embeddings for
    """
    return asyncio.get_event_loop().run_until_complete(
        _delete_document_embeddings_async(document_id)
    )


async def _delete_document_embeddings_async(document_id: str) -> dict:
    """Async implementation of embedding deletion."""
    vector_store = get_vector_store()
    await vector_store.delete_by_filter({"document_id": document_id})
    return {"document_id": document_id, "deleted": True}
