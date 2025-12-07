from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class AttachmentType(str, Enum):
    PDF = "pdf"
    DOCX = "docx"
    XLSX = "xlsx"
    IMAGE = "image"
    OTHER = "other"


class DocumentType(str, Enum):
    EMAIL_BODY = "email_body"
    ATTACHMENT = "attachment"


class Attachment(BaseModel):
    """Represents an email attachment"""
    id: str
    name: str
    content_type: str
    size: int  # in bytes
    content_bytes: Optional[bytes] = None
    is_inline: bool = False
    last_modified_datetime: datetime


class OutlookEmailAddress(BaseModel):
    """Outlook email address format"""
    address: EmailStr
    name: str


class OutlookRecipient(BaseModel):
    """Outlook recipient format"""
    email_address: OutlookEmailAddress


class OutlookItemBody(BaseModel):
    """Outlook email body format"""
    content_type: str  # "HTML" or "Text"
    content: str


class OutlookEmail(BaseModel):
    """Microsoft Outlook API email response format"""
    id: str  # Unique email ID from Outlook
    conversation_id: str  # Thread ID
    subject: str
    body: OutlookItemBody
    body_preview: str
    importance: str  # "low", "normal", "high"
    has_attachments: bool
    is_read: bool
    received_date_time: datetime
    sent_date_time: datetime
    from_: OutlookRecipient = Field(alias="from")
    to_recipients: List[OutlookRecipient]
    cc_recipients: Optional[List[OutlookRecipient]] = []
    categories: List[str] = []
    attachments: Optional[List[Attachment]] = []


class EmailIndexRequest(BaseModel):
    """Request to index an email"""
    email: OutlookEmail


class EmailUpdateRequest(BaseModel):
    """Request to update an indexed email"""
    email: OutlookEmail
    version: int = 1


class EmailDeleteRequest(BaseModel):
    """Request to delete an indexed email"""
    email_id: str


class QueryFilter(BaseModel):
    """Filters for query endpoint"""
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    sender: Optional[str] = None
    recipient: Optional[str] = None
    doc_type: Optional[DocumentType] = None
    attachment_type: Optional[AttachmentType] = None
    has_attachments: Optional[bool] = None


class QueryRequest(BaseModel):
    """Natural language query request"""
    query: str
    filters: Optional[QueryFilter] = None
    top_k: int = Field(default=5, ge=1, le=20)
    include_citations: bool = True


class Citation(BaseModel):
    """Source citation for query response"""
    email_id: str
    subject: str
    sender: str
    date: datetime
    doc_type: DocumentType
    snippet: str
    page_number: Optional[int] = None
    attachment_name: Optional[str] = None


class QueryResponse(BaseModel):
    """Response from query endpoint"""
    answer: str
    citations: List[Citation]
    metadata: Dict[str, Any] = Field(default_factory=dict)


class IndexingStatus(BaseModel):
    """Status of an indexing operation"""
    email_id: str
    status: str  # "success", "failed", "processing"
    message: str
    indexed_at: datetime
    chunks_created: int = 0
    attachments_processed: int = 0


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    milvus_connected: bool
    collection_exists: bool
    total_documents: int = 0
