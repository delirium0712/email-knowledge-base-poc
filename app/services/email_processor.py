"""
Email processor for converting Outlook emails into LlamaIndex documents
"""

import re
from typing import List, Tuple
from datetime import datetime
from llama_index.core import Document
from llama_index.core.schema import TextNode
from bs4 import BeautifulSoup
from app.models.schemas import OutlookEmail, Attachment, DocumentType
from app.services.document_parser import DocumentParser
from app.utils.logging_config import get_logger

logger = get_logger(__name__)


class EmailProcessor:
    """Process emails and attachments into LlamaIndex documents"""

    @staticmethod
    def clean_html_body(html_content: str) -> str:
        """Extract clean text from HTML email body"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')

            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()

            # Get text
            text = soup.get_text()

            # Break into lines and remove leading/trailing space
            lines = (line.strip() for line in text.splitlines())

            # Break multi-headlines into a line each
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))

            # Drop blank lines
            text = '\n'.join(chunk for chunk in chunks if chunk)

            return text

        except Exception as e:
            logger.warning(f"Failed to parse HTML, using raw content: {str(e)}")
            return html_content

    @staticmethod
    def extract_email_metadata(email: OutlookEmail) -> dict:
        """Extract metadata from email for filtering and retrieval"""
        return {
            "email_id": email.id,
            "conversation_id": email.conversation_id,
            "subject": email.subject,
            "sender": email.from_.email_address.address,
            "sender_name": email.from_.email_address.name,
            "recipients": [r.email_address.address for r in email.to_recipients],
            "cc_recipients": [r.email_address.address for r in email.cc_recipients] if email.cc_recipients else [],
            "date": email.received_date_time.isoformat(),
            "sent_date": email.sent_date_time.isoformat(),
            "importance": email.importance,
            "categories": email.categories,
            "has_attachments": email.has_attachments,
            "is_read": email.is_read,
            "doc_type": DocumentType.EMAIL_BODY,
            "doc_version": 1,
        }

    @staticmethod
    def create_email_document(email: OutlookEmail) -> Document:
        """
        Create a LlamaIndex Document from email body
        Includes metadata for filtering and context
        """
        # Clean email body
        if email.body.content_type.lower() == "html":
            body_text = EmailProcessor.clean_html_body(email.body.content)
        else:
            body_text = email.body.content

        # Create structured text with metadata context
        email_text = f"""
Subject: {email.subject}
From: {email.from_.email_address.name} <{email.from_.email_address.address}>
To: {', '.join([r.email_address.name for r in email.to_recipients])}
Date: {email.received_date_time.strftime('%B %d, %Y at %I:%M %p')}
Categories: {', '.join(email.categories) if email.categories else 'None'}

{body_text}
        """.strip()

        metadata = EmailProcessor.extract_email_metadata(email)

        doc = Document(
            text=email_text,
            metadata=metadata,
            id_=email.id,
        )

        logger.info(
            f"Created email document",
            email_id=email.id,
            subject=email.subject,
            text_length=len(email_text)
        )

        return doc

    @staticmethod
    def create_attachment_documents(
        email: OutlookEmail,
        attachment_contents: List[Tuple[Attachment, bytes]]
    ) -> List[Document]:
        """
        Create LlamaIndex Documents from email attachments
        Returns list of documents with parsed content
        """
        documents = []

        for attachment, content_bytes in attachment_contents:
            # Parse attachment content
            parsed_text = DocumentParser.parse_attachment(attachment, content_bytes)

            if not parsed_text or len(parsed_text.strip()) < 10:
                logger.warning(
                    f"Skipping attachment with insufficient content",
                    attachment_name=attachment.name
                )
                continue

            # Get attachment type
            attachment_type = DocumentParser.get_attachment_type(attachment.content_type)

            # Create metadata
            metadata = EmailProcessor.extract_email_metadata(email)
            metadata.update({
                "doc_type": DocumentType.ATTACHMENT,
                "attachment_id": attachment.id,
                "attachment_name": attachment.name,
                "attachment_type": attachment_type,
                "attachment_size": attachment.size,
            })

            # Create structured text
            attachment_text = f"""
[Attachment: {attachment.name}]
From Email: {email.subject}
Sender: {email.from_.email_address.name}
Date: {email.received_date_time.strftime('%B %d, %Y')}

{parsed_text}
            """.strip()

            doc = Document(
                text=attachment_text,
                metadata=metadata,
                id_=f"{email.id}_{attachment.id}",
            )

            documents.append(doc)

            logger.info(
                f"Created attachment document",
                email_id=email.id,
                attachment_name=attachment.name,
                text_length=len(parsed_text)
            )

        return documents

    @staticmethod
    def process_email(
        email: OutlookEmail,
        attachment_contents: List[Tuple[Attachment, bytes]] = None
    ) -> Tuple[Document, List[Document]]:
        """
        Process email and attachments into documents
        Returns: (email_document, attachment_documents)
        """
        logger.log_workflow_step(
            step="email_processing_started",
            email_id=email.id,
            status="processing",
            details={"subject": email.subject, "has_attachments": email.has_attachments}
        )

        # Create email body document
        email_doc = EmailProcessor.create_email_document(email)

        # Create attachment documents
        attachment_docs = []
        if attachment_contents:
            attachment_docs = EmailProcessor.create_attachment_documents(
                email, attachment_contents
            )

        logger.log_workflow_step(
            step="email_processing_completed",
            email_id=email.id,
            status="success",
            details={
                "email_doc_created": True,
                "attachment_docs_created": len(attachment_docs)
            }
        )

        return email_doc, attachment_docs
