from fastapi import APIRouter

from src.models.schemas import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Check the health of the service."""
    services = {}

    # Check MongoDB
    try:
        from src.db import MongoDB

        if MongoDB._client:
            await MongoDB._client.admin.command("ping")
            services["mongodb"] = True
        else:
            services["mongodb"] = False
    except Exception:
        services["mongodb"] = False

    # Check Redis
    try:
        import redis

        from src.config import get_settings

        settings = get_settings()
        r = redis.from_url(settings.redis_url)
        r.ping()
        services["redis"] = True
    except Exception:
        services["redis"] = False

    # Check ChromaDB
    try:
        from src.services.vector_store import get_vector_store

        store = get_vector_store()
        await store.count()
        services["chromadb"] = True
    except Exception:
        services["chromadb"] = False

    all_healthy = all(services.values())

    return HealthResponse(
        status="healthy" if all_healthy else "unhealthy",
        version="0.1.0",
        services=services,
    )


@router.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "Gatewallah AI",
        "version": "0.1.0",
        "docs": "/docs",
    }
