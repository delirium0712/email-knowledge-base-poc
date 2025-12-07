"""
Query engine service for RAG queries with metadata filtering
"""

import time
from typing import List, Optional
from datetime import datetime
from llama_index.core import VectorStoreIndex
from llama_index.core.vector_stores import MetadataFilters, ExactMatchFilter, MetadataFilter
from llama_index.core.retrievers import VectorIndexRetriever
from llama_index.llms.ollama import Ollama
from llama_index.core import Settings
from app.models.schemas import QueryRequest, QueryResponse, Citation, QueryFilter, DocumentType
from app.config import get_settings
from app.utils.logging_config import get_logger

logger = get_logger(__name__)


class QueryEngineService:
    """Service for querying the vector store with RAG"""

    def __init__(self, vector_store_index: VectorStoreIndex):
        self.settings = get_settings()
        self.index = vector_store_index
        self._initialize_llm()

    def _initialize_llm(self):
        """Initialize local LLM (Ollama)"""
        try:
            logger.info(
                "Initializing LLM",
                base_url=self.settings.ollama_base_url,
                model=self.settings.ollama_model
            )

            self.llm = Ollama(
                model=self.settings.ollama_model,
                base_url=self.settings.ollama_base_url,
                request_timeout=120.0,
            )

            # Set global LLM in LlamaIndex
            Settings.llm = self.llm

            logger.info("LLM initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize LLM: {str(e)}")
            logger.warning("Queries will fail without LLM. Make sure Ollama is running.")

    def _build_metadata_filters(self, filter_params: Optional[QueryFilter]) -> Optional[MetadataFilters]:
        """Build metadata filters from query filter parameters"""
        if not filter_params:
            return None

        filters = []

        # Date range filter
        if filter_params.start_date:
            filters.append(
                MetadataFilter(
                    key="date",
                    value=filter_params.start_date.isoformat(),
                    operator=">=",
                )
            )

        if filter_params.end_date:
            filters.append(
                MetadataFilter(
                    key="date",
                    value=filter_params.end_date.isoformat(),
                    operator="<=",
                )
            )

        # Sender filter
        if filter_params.sender:
            filters.append(
                ExactMatchFilter(
                    key="sender",
                    value=filter_params.sender,
                )
            )

        # Recipient filter
        if filter_params.recipient:
            # Note: recipients is a list, this might need custom handling
            filters.append(
                MetadataFilter(
                    key="recipients",
                    value=filter_params.recipient,
                    operator="contains",
                )
            )

        # Document type filter
        if filter_params.doc_type:
            filters.append(
                ExactMatchFilter(
                    key="doc_type",
                    value=filter_params.doc_type,
                )
            )

        # Attachment type filter
        if filter_params.attachment_type:
            filters.append(
                ExactMatchFilter(
                    key="attachment_type",
                    value=filter_params.attachment_type,
                )
            )

        # Has attachments filter
        if filter_params.has_attachments is not None:
            filters.append(
                ExactMatchFilter(
                    key="has_attachments",
                    value=filter_params.has_attachments,
                )
            )

        if not filters:
            return None

        return MetadataFilters(filters=filters)

    def _extract_citations(self, source_nodes) -> List[Citation]:
        """Extract citations from retrieved source nodes"""
        citations = []

        for node in source_nodes:
            metadata = node.node.metadata

            citation = Citation(
                email_id=metadata.get("email_id", ""),
                subject=metadata.get("subject", ""),
                sender=metadata.get("sender_name", metadata.get("sender", "")),
                date=datetime.fromisoformat(metadata.get("date", datetime.now().isoformat())),
                doc_type=metadata.get("doc_type", DocumentType.EMAIL_BODY),
                snippet=node.node.get_content()[:200] + "...",
                attachment_name=metadata.get("attachment_name"),
            )

            citations.append(citation)

        return citations

    def query(self, request: QueryRequest) -> QueryResponse:
        """
        Execute RAG query with optional metadata filtering
        Returns answer with citations
        """
        start_time = time.time()

        logger.info(
            f"Executing query",
            query=request.query[:100],
            filters=request.filters.dict() if request.filters else None,
            top_k=request.top_k
        )

        try:
            # Build metadata filters
            metadata_filters = self._build_metadata_filters(request.filters)

            # Create retriever with filters
            retriever = VectorIndexRetriever(
                index=self.index,
                similarity_top_k=request.top_k,
                filters=metadata_filters,
            )

            # Create query engine
            query_engine = self.index.as_query_engine(
                similarity_top_k=request.top_k,
                filters=metadata_filters,
                response_mode="tree_summarize",  # Better for longer contexts
            )

            # Execute query
            response = query_engine.query(request.query)

            # Extract citations
            citations = []
            if request.include_citations and hasattr(response, 'source_nodes'):
                citations = self._extract_citations(response.source_nodes)

            end_time = time.time()
            duration = end_time - start_time

            # Log metrics
            metrics = {
                "query": request.query[:100],
                "duration_seconds": round(duration, 2),
                "num_sources": len(citations),
                "filters_applied": metadata_filters is not None,
            }

            logger.log_query_metrics(request.query, metrics)

            return QueryResponse(
                answer=str(response),
                citations=citations,
                metadata=metrics,
            )

        except Exception as e:
            logger.error(f"Query execution failed: {str(e)}")
            raise

    def summarize_emails(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        sender: Optional[str] = None
    ) -> QueryResponse:
        """
        Convenience method: Summarize emails with optional filters
        """
        # Build query based on filters
        query_parts = ["Summarize the key points from"]

        if sender:
            query_parts.append(f"emails from {sender}")
        else:
            query_parts.append("all emails")

        if start_date and end_date:
            query_parts.append(f"between {start_date.strftime('%B %d')} and {end_date.strftime('%B %d, %Y')}")
        elif start_date:
            query_parts.append(f"since {start_date.strftime('%B %d, %Y')}")
        elif end_date:
            query_parts.append(f"until {end_date.strftime('%B %d, %Y')}")

        query = " ".join(query_parts)

        filter_params = QueryFilter(
            start_date=start_date,
            end_date=end_date,
            sender=sender,
        )

        request = QueryRequest(
            query=query,
            filters=filter_params,
            top_k=10,
            include_citations=True,
        )

        return self.query(request)

    def extract_action_items(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> QueryResponse:
        """
        Convenience method: Extract action items from emails
        """
        query = "Extract all action items, tasks, and to-do items mentioned in the emails. List them clearly."

        filter_params = QueryFilter(
            start_date=start_date,
            end_date=end_date,
        )

        request = QueryRequest(
            query=query,
            filters=filter_params,
            top_k=15,
            include_citations=True,
        )

        return self.query(request)
