"""
Main FastAPI application
Email Knowledge Base POC with LlamaIndex, Milvus, and Ollama
"""

from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import get_settings
from app.models.schemas import HealthResponse
from app.services import VectorStoreService, QueryEngineService
from app.api import (
    emails_router,
    query_router,
    set_vector_store_service,
    set_query_engine_service,
)
from app.utils import initialize_embedding_model, get_logger

logger = get_logger(__name__)
settings = get_settings()

# Global services
vector_store_service: VectorStoreService = None
query_engine_service: QueryEngineService = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    global vector_store_service, query_engine_service

    # Startup
    logger.info("Starting Email Knowledge Base API")

    try:
        # Initialize embedding model
        logger.info("Initializing embedding model...")
        initialize_embedding_model()

        # Initialize vector store
        logger.info("Initializing vector store...")
        vector_store_service = VectorStoreService()

        # Initialize query engine
        logger.info("Initializing query engine...")
        query_engine_service = QueryEngineService(vector_store_service.index)

        # Set services in routers
        set_vector_store_service(vector_store_service)
        set_query_engine_service(query_engine_service)

        logger.info("All services initialized successfully")

    except Exception as e:
        logger.error(f"Failed to initialize services: {str(e)}")
        raise

    yield

    # Shutdown
    logger.info("Shutting down Email Knowledge Base API")


# Create FastAPI app
app = FastAPI(
    title="Email Knowledge Base API",
    description="POC for email indexing and RAG queries with LlamaIndex, Milvus, and Ollama",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(emails_router)
app.include_router(query_router)


@app.get("/", status_code=status.HTTP_200_OK)
async def root():
    """Root endpoint"""
    return {
        "message": "Email Knowledge Base API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health", response_model=HealthResponse, status_code=status.HTTP_200_OK)
async def health_check():
    """Health check endpoint"""
    try:
        # Check Milvus connection
        milvus_connected = vector_store_service.health_check()

        # Get collection stats
        stats = vector_store_service.get_collection_stats()

        return HealthResponse(
            status="healthy" if milvus_connected else "degraded",
            milvus_connected=milvus_connected,
            collection_exists=stats.get("collection_exists", False),
            total_documents=stats.get("total_entities", 0),
        )

    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return HealthResponse(
            status="unhealthy",
            milvus_connected=False,
            collection_exists=False,
            total_documents=0,
        )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True,
        log_level=settings.log_level.lower(),
    )
