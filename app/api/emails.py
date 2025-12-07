"""
Email CRUD endpoints
"""

from fastapi import APIRouter, HTTPException, status
from datetime import datetime
from typing import List
from app.models.schemas import (
    EmailIndexRequest,
    EmailUpdateRequest,
    EmailDeleteRequest,
    IndexingStatus,
)
from app.services import EmailProcessor, VectorStoreService
from app.utils.logging_config import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/emails", tags=["emails"])

# Global vector store service (initialized in main.py)
vector_store_service: VectorStoreService = None


def set_vector_store_service(service: VectorStoreService):
    """Set the vector store service instance"""
    global vector_store_service
    vector_store_service = service


@router.post("/index", response_model=IndexingStatus, status_code=status.HTTP_201_CREATED)
async def index_email(request: EmailIndexRequest):
    """
    Index a new email and its attachments
    This demonstrates INCREMENTAL indexing - no full reload required
    """
    email = request.email

    logger.info(f"Received request to index email", email_id=email.id, subject=email.subject)

    try:
        # Step 1: Process email and attachments into documents
        # In real implementation, you would fetch attachment bytes from Outlook API
        # For POC, we'll process email body only (attachments can be added similarly)
        attachment_contents = []

        # TODO: For real implementation with actual attachments:
        # for attachment in email.attachments:
        #     content_bytes = fetch_attachment_from_outlook(attachment.id)
        #     attachment_contents.append((attachment, content_bytes))

        email_doc, attachment_docs = EmailProcessor.process_email(
            email,
            attachment_contents
        )

        # Step 2: Add to vector store (INCREMENTAL OPERATION)
        all_docs = [email_doc] + attachment_docs

        metrics = vector_store_service.add_documents(all_docs, email.id)

        return IndexingStatus(
            email_id=email.id,
            status="success",
            message=f"Email and {len(attachment_docs)} attachments indexed successfully",
            indexed_at=datetime.now(),
            chunks_created=metrics["num_chunks"],
            attachments_processed=len(attachment_docs),
        )

    except Exception as e:
        logger.error(f"Failed to index email", email_id=email.id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to index email: {str(e)}"
        )


@router.put("/{email_id}", response_model=IndexingStatus)
async def update_email(email_id: str, request: EmailUpdateRequest):
    """
    Update an indexed email
    This demonstrates INCREMENTAL update - deletes old version and adds new
    NO FULL RELOAD required
    """
    email = request.email

    logger.info(f"Received request to update email", email_id=email_id, version=request.version)

    if email.id != email_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email ID in path does not match email ID in body"
        )

    try:
        # Process updated email
        attachment_contents = []
        email_doc, attachment_docs = EmailProcessor.process_email(
            email,
            attachment_contents
        )

        # Update in vector store (delete old + add new)
        all_docs = [email_doc] + attachment_docs

        metrics = vector_store_service.update_documents(
            email_id,
            all_docs,
            request.version
        )

        return IndexingStatus(
            email_id=email_id,
            status="success",
            message=f"Email updated to version {request.version}",
            indexed_at=datetime.now(),
            chunks_created=metrics["num_chunks"],
            attachments_processed=len(attachment_docs),
        )

    except Exception as e:
        logger.error(f"Failed to update email", email_id=email_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update email: {str(e)}"
        )


@router.delete("/{email_id}", status_code=status.HTTP_200_OK)
async def delete_email(email_id: str):
    """
    Delete an email from the index (hard delete)
    This demonstrates INCREMENTAL deletion - NO FULL RELOAD required
    """
    logger.info(f"Received request to delete email", email_id=email_id)

    try:
        num_deleted = vector_store_service.delete_by_email_id(email_id)

        return {
            "email_id": email_id,
            "status": "success",
            "message": f"Deleted {num_deleted} document chunks for email",
            "num_deleted": num_deleted,
        }

    except Exception as e:
        logger.error(f"Failed to delete email", email_id=email_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete email: {str(e)}"
        )


@router.post("/batch-index", response_model=List[IndexingStatus])
async def batch_index_emails(emails: List[EmailIndexRequest]):
    """
    Index multiple emails in batch
    Demonstrates efficient bulk indexing
    """
    logger.info(f"Received batch index request for {len(emails)} emails")

    results = []

    for email_request in emails:
        try:
            result = await index_email(email_request)
            results.append(result)
        except Exception as e:
            # Continue with other emails even if one fails
            logger.error(
                f"Failed to index email in batch",
                email_id=email_request.email.id,
                error=str(e)
            )
            results.append(
                IndexingStatus(
                    email_id=email_request.email.id,
                    status="failed",
                    message=f"Error: {str(e)}",
                    indexed_at=datetime.now(),
                    chunks_created=0,
                    attachments_processed=0,
                )
            )

    return results
