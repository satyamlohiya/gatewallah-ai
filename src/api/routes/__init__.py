from fastapi import APIRouter

from .health import router as health_router
from .documents import router as documents_router
from .questions import router as questions_router
from .search import router as search_router

# Create main API router
api_router = APIRouter(prefix="/api")

# Include all routers
api_router.include_router(health_router)
api_router.include_router(documents_router)
api_router.include_router(questions_router)
api_router.include_router(search_router)

__all__ = ["api_router"]
