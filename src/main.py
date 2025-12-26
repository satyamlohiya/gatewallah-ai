from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes import api_router
from src.config import get_settings
from src.db import MongoDB


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    settings = get_settings()
    print(f"Starting Gatewallah AI Service...")
    print(f"Debug mode: {settings.debug}")

    # Connect to MongoDB
    try:
        await MongoDB.connect()
        print("Connected to MongoDB")
    except Exception as e:
        print(f"Warning: Could not connect to MongoDB: {e}")

    yield

    # Shutdown
    print("Shutting down Gatewallah AI Service...")
    await MongoDB.disconnect()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title="Gatewallah AI Service",
        description="AI service for document processing, vector embeddings, and question generation",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs" if settings.debug else None,
        redoc_url="/redoc" if settings.debug else None,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately in production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API routes
    app.include_router(api_router)

    # Root redirect to health
    from src.api.routes.health import router as health_router
    app.include_router(health_router)

    return app


# Create app instance
app = create_app()


if __name__ == "__main__":
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "src.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
    )
