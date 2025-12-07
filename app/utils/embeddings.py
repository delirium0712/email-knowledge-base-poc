"""
Embedding utilities for local embedding model
"""

from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.core import Settings
from functools import lru_cache
from app.config import get_settings
from app.utils.logging_config import get_logger

logger = get_logger(__name__)


@lru_cache()
def get_embedding_model() -> HuggingFaceEmbedding:
    """
    Initialize and return the local embedding model
    Uses caching to avoid reloading the model
    """
    settings = get_settings()

    logger.info(
        f"Initializing embedding model",
        model_name=settings.embedding_model_name,
        dimension=settings.embedding_dim
    )

    try:
        embed_model = HuggingFaceEmbedding(
            model_name=settings.embedding_model_name,
            cache_folder="./model_cache"
        )

        # Set global embedding model in LlamaIndex
        Settings.embed_model = embed_model

        logger.info("Embedding model initialized successfully")

        return embed_model

    except Exception as e:
        logger.error(f"Failed to initialize embedding model: {str(e)}")
        raise


def initialize_embedding_model():
    """Initialize the embedding model (called on startup)"""
    return get_embedding_model()
