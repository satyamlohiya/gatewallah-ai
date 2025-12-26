from fastapi import APIRouter

from src.models.schemas import SearchRequest, SearchResponse, SearchResultItem
from src.services.embeddings import get_embeddings
from src.services.vector_store import get_vector_store

router = APIRouter(prefix="/search", tags=["Search"])


@router.post("", response_model=SearchResponse)
async def semantic_search(request: SearchRequest):
    """
    Perform semantic search across all documents.

    Optionally filter by document_id to search within a specific document.
    """
    embeddings = get_embeddings()
    vector_store = get_vector_store()

    # Generate query embedding
    query_embedding = await embeddings.embed_query(request.query)

    # Build filter
    filter_dict = None
    if request.document_id:
        filter_dict = {"document_id": request.document_id}

    # Search
    results = await vector_store.search(
        query_embedding=query_embedding,
        k=request.k,
        filter=filter_dict,
    )

    # Format results
    search_results = []
    for result in results:
        search_results.append(
            SearchResultItem(
                content=result.content,
                score=result.score,
                document_id=result.metadata.get("document_id"),
                chunk_index=result.metadata.get("chunk_index"),
                metadata=result.metadata,
            )
        )

    return SearchResponse(
        query=request.query,
        results=search_results,
        total=len(search_results),
    )


@router.post("/multi")
async def multi_query_search(
    queries: list[str],
    k: int = 5,
    document_id: str = None,
):
    """
    Search with multiple queries and combine results.

    Useful for complex topics that can be expressed in multiple ways.
    """
    embeddings = get_embeddings()
    vector_store = get_vector_store()

    all_results = {}

    for query in queries:
        query_embedding = await embeddings.embed_query(query)

        filter_dict = None
        if document_id:
            filter_dict = {"document_id": document_id}

        results = await vector_store.search(
            query_embedding=query_embedding,
            k=k,
            filter=filter_dict,
        )

        # Merge results, keeping highest score for each document
        for result in results:
            if result.id not in all_results:
                all_results[result.id] = {
                    "content": result.content,
                    "score": result.score,
                    "document_id": result.metadata.get("document_id"),
                    "chunk_index": result.metadata.get("chunk_index"),
                    "metadata": result.metadata,
                    "matched_queries": [query],
                }
            else:
                all_results[result.id]["score"] = max(
                    all_results[result.id]["score"], result.score
                )
                all_results[result.id]["matched_queries"].append(query)

    # Sort by score and convert to list
    sorted_results = sorted(
        all_results.values(), key=lambda x: x["score"], reverse=True
    )[:k]

    return {
        "queries": queries,
        "results": sorted_results,
        "total": len(sorted_results),
    }


@router.get("/stats")
async def get_search_stats():
    """Get vector store statistics."""
    vector_store = get_vector_store()
    count = await vector_store.count()

    return {
        "total_chunks": count,
        "index_status": "ready" if count > 0 else "empty",
    }
