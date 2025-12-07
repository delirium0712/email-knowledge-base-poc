"""
Document parser for extracting text from various file formats
Supports: PDF, DOCX, XLSX, Images (with OCR)
"""

import io
from typing import List, Optional
from PyPDF2 import PdfReader
from docx import Document as DocxDocument
from openpyxl import load_workbook
from PIL import Image
import pytesseract
from app.models.schemas import Attachment, AttachmentType
from app.utils.logging_config import get_logger

logger = get_logger(__name__)


class DocumentParser:
    """Parser for different document types"""

    @staticmethod
    def get_attachment_type(content_type: str) -> AttachmentType:
        """Determine attachment type from content type"""
        type_mapping = {
            "application/pdf": AttachmentType.PDF,
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document": AttachmentType.DOCX,
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": AttachmentType.XLSX,
            "image/png": AttachmentType.IMAGE,
            "image/jpeg": AttachmentType.IMAGE,
            "image/jpg": AttachmentType.IMAGE,
        }
        return type_mapping.get(content_type, AttachmentType.OTHER)

    @staticmethod
    def parse_pdf(content_bytes: bytes) -> str:
        """Extract text from PDF"""
        try:
            pdf_file = io.BytesIO(content_bytes)
            reader = PdfReader(pdf_file)

            text_parts = []
            for page_num, page in enumerate(reader.pages, 1):
                text = page.extract_text()
                if text.strip():
                    text_parts.append(f"[Page {page_num}]\n{text}")

            return "\n\n".join(text_parts)

        except Exception as e:
            logger.error(f"Failed to parse PDF: {str(e)}")
            return ""

    @staticmethod
    def parse_docx(content_bytes: bytes) -> str:
        """Extract text from DOCX"""
        try:
            docx_file = io.BytesIO(content_bytes)
            doc = DocxDocument(docx_file)

            text_parts = []

            # Extract paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text)

            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    row_data = [cell.text.strip() for cell in row.cells]
                    text_parts.append(" | ".join(row_data))

            return "\n\n".join(text_parts)

        except Exception as e:
            logger.error(f"Failed to parse DOCX: {str(e)}")
            return ""

    @staticmethod
    def parse_xlsx(content_bytes: bytes) -> str:
        """Extract text from XLSX"""
        try:
            xlsx_file = io.BytesIO(content_bytes)
            workbook = load_workbook(xlsx_file, data_only=True)

            text_parts = []

            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                text_parts.append(f"[Sheet: {sheet_name}]")

                # Extract all non-empty cells
                for row in sheet.iter_rows(values_only=True):
                    row_data = [str(cell) if cell is not None else "" for cell in row]
                    row_text = " | ".join(row_data).strip()
                    if row_text:
                        text_parts.append(row_text)

                text_parts.append("")  # Add spacing between sheets

            return "\n".join(text_parts)

        except Exception as e:
            logger.error(f"Failed to parse XLSX: {str(e)}")
            return ""

    @staticmethod
    def parse_image(content_bytes: bytes) -> str:
        """Extract text from image using OCR"""
        try:
            image = Image.open(io.BytesIO(content_bytes))
            text = pytesseract.image_to_string(image)
            return text.strip()

        except Exception as e:
            logger.error(f"Failed to parse image with OCR: {str(e)}")
            return ""

    @staticmethod
    def parse_attachment(attachment: Attachment, content_bytes: bytes) -> str:
        """
        Parse attachment based on content type
        Returns extracted text content
        """
        attachment_type = DocumentParser.get_attachment_type(attachment.content_type)

        logger.info(
            f"Parsing attachment",
            name=attachment.name,
            type=attachment_type,
            size=attachment.size
        )

        if attachment_type == AttachmentType.PDF:
            return DocumentParser.parse_pdf(content_bytes)
        elif attachment_type == AttachmentType.DOCX:
            return DocumentParser.parse_docx(content_bytes)
        elif attachment_type == AttachmentType.XLSX:
            return DocumentParser.parse_xlsx(content_bytes)
        elif attachment_type == AttachmentType.IMAGE:
            return DocumentParser.parse_image(content_bytes)
        else:
            logger.warning(f"Unsupported attachment type: {attachment.content_type}")
            return ""
