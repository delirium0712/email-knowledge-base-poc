"""
Query endpoints for RAG
"""

from fastapi import APIRouter, HTTPException, status
from datetime import datetime
from app.models.schemas import QueryRequest, QueryResponse
from app.services import QueryEngineService
from app.utils.logging_config import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/query", tags=["query"])

# Global query engine service (initialized in main.py)
query_engine_service: QueryEngineService = None


def set_query_engine_service(service: QueryEngineService):
    """Set the query engine service instance"""
    global query_engine_service
    query_engine_service = service


@router.post("/", response_model=QueryResponse)
async def query_knowledge_base(request: QueryRequest):
    """
    Query the email knowledge base using natural language
    Supports metadata filtering for precise results
    """
    logger.info(
        f"Received query request",
        query=request.query[:100],
        filters=request.filters.dict() if request.filters else None
    )

    try:
        response = query_engine_service.query(request)
        return response

    except Exception as e:
        logger.error(f"Query failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Query execution failed: {str(e)}"
        )


@router.post("/summarize-today", response_model=QueryResponse)
async def summarize_todays_emails():
    """
    Convenience endpoint: Summarize all emails received today
    """
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    try:
        response = query_engine_service.summarize_emails(
            start_date=today,
            end_date=datetime.now()
        )
        return response

    except Exception as e:
        logger.error(f"Failed to summarize today's emails: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to summarize: {str(e)}"
        )


@router.post("/action-items", response_model=QueryResponse)
async def extract_action_items(start_date: datetime = None, end_date: datetime = None):
    """
    Convenience endpoint: Extract action items from emails
    """
    try:
        response = query_engine_service.extract_action_items(
            start_date=start_date,
            end_date=end_date
        )
        return response

    except Exception as e:
        logger.error(f"Failed to extract action items: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to extract action items: {str(e)}"
        )
