"""
Vector store service for Milvus integration
Handles CRUD operations on the vector database
"""

import time
from typing import List, Optional, Dict, Any
from datetime import datetime
from llama_index.core import VectorStoreIndex, StorageContext, Document
from llama_index.vector_stores.milvus import MilvusVectorStore
from llama_index.core.schema import TextNode
from llama_index.core.node_parser import SentenceSplitter
from pymilvus import connections, utility, Collection
from app.config import get_settings
from app.utils.logging_config import get_logger
from app.utils.embeddings import get_embedding_model

logger = get_logger(__name__)
settings = get_settings()


class VectorStoreService:
    """Service for managing vector store operations"""

    def __init__(self):
        self.settings = get_settings()
        self.vector_store = None
        self.index = None
        self.node_parser = SentenceSplitter(
            chunk_size=self.settings.chunk_size,
            chunk_overlap=self.settings.chunk_overlap,
        )
        self._initialize_milvus()

    def _initialize_milvus(self):
        """Initialize Milvus connection and vector store"""
        try:
            logger.info(
                "Connecting to Milvus",
                host=self.settings.milvus_host,
                port=self.settings.milvus_port
            )

            # Initialize embedding model first
            embed_model = get_embedding_model()

            # Create vector store with proper http:// prefix
            uri = f"http://{self.settings.milvus_host}:{self.settings.milvus_port}"
            self.vector_store = MilvusVectorStore(
                uri=uri,
                collection_name=self.settings.milvus_collection_name,
                dim=self.settings.embedding_dim,
                overwrite=False,
            )

            # Create storage context
            storage_context = StorageContext.from_defaults(
                vector_store=self.vector_store
            )

            # Initialize or load index
            if self._collection_exists():
                logger.info(f"Loading existing collection: {self.settings.milvus_collection_name}")
                self.index = VectorStoreIndex.from_vector_store(
                    vector_store=self.vector_store,
                    embed_model=embed_model,
                )
            else:
                logger.info(f"Creating new collection: {self.settings.milvus_collection_name}")
                self.index = VectorStoreIndex(
                    [],
                    storage_context=storage_context,
                    embed_model=embed_model,
                )

            logger.info("Milvus vector store initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize Milvus: {str(e)}")
            raise

    def _collection_exists(self) -> bool:
        """Check if collection exists"""
        try:
            connections.connect(
                alias="default",
                host=self.settings.milvus_host,
                port=str(self.settings.milvus_port)
            )
            exists = utility.has_collection(self.settings.milvus_collection_name)
            return exists
        except Exception as e:
            logger.warning(f"Error checking collection existence: {str(e)}")
            return False

    def add_documents(
        self,
        documents: List[Document],
        email_id: str
    ) -> Dict[str, Any]:
        """
        Add documents to vector store (incremental operation)
        This demonstrates the PROPER way - no full reload needed
        """
        start_time = time.time()

        logger.log_workflow_step(
            step="vector_indexing_started",
            email_id=email_id,
            status="processing",
            details={"num_documents": len(documents)}
        )

        try:
            # Parse documents into nodes (chunks)
            nodes = []
            for doc in documents:
                doc_nodes = self.node_parser.get_nodes_from_documents([doc])
                nodes.extend(doc_nodes)

            logger.info(
                f"Created nodes from documents",
                email_id=email_id,
                num_nodes=len(nodes)
            )

            # Insert nodes into vector store (incremental operation)
            # This is the KEY: we're adding nodes, not reloading the entire index
            self.index.insert_nodes(nodes)

            end_time = time.time()
            duration = end_time - start_time

            metrics = {
                "num_documents": len(documents),
                "num_chunks": len(nodes),
                "duration_seconds": round(duration, 2),
            }

            logger.log_workflow_step(
                step="vector_indexing_completed",
                email_id=email_id,
                status="success",
                details=metrics
            )

            logger.log_indexing_metrics(email_id, metrics)

            return metrics

        except Exception as e:
            logger.error(
                f"Failed to add documents to vector store",
                email_id=email_id,
                error=str(e)
            )
            raise

    def update_documents(
        self,
        email_id: str,
        new_documents: List[Document],
        version: int
    ) -> Dict[str, Any]:
        """
        Update documents for an email (delete old + insert new)
        This demonstrates proper update without full reload
        """
        start_time = time.time()

        logger.log_workflow_step(
            step="vector_update_started",
            email_id=email_id,
            status="processing",
            details={"version": version}
        )

        try:
            # Step 1: Delete old version
            self.delete_by_email_id(email_id)

            # Step 2: Update version in metadata
            for doc in new_documents:
                doc.metadata["doc_version"] = version

            # Step 3: Add new documents
            metrics = self.add_documents(new_documents, email_id)

            end_time = time.time()
            metrics["duration_seconds"] = round(end_time - start_time, 2)
            metrics["operation"] = "update"
            metrics["version"] = version

            logger.log_workflow_step(
                step="vector_update_completed",
                email_id=email_id,
                status="success",
                details=metrics
            )

            return metrics

        except Exception as e:
            logger.error(
                f"Failed to update documents in vector store",
                email_id=email_id,
                error=str(e)
            )
            raise

    def delete_by_email_id(self, email_id: str) -> int:
        """
        Delete all documents for a given email_id (hard delete)
        This demonstrates proper deletion without full reload
        """
        logger.log_workflow_step(
            step="vector_deletion_started",
            email_id=email_id,
            status="processing"
        )

        try:
            # Get the underlying Milvus collection
            # We need to delete by metadata filter
            # Note: LlamaIndex doesn't have a direct delete_by_metadata method,
            # so we use the Milvus client directly

            connections.connect(
                alias="default",
                host=self.settings.milvus_host,
                port=str(self.settings.milvus_port)
            )

            if not utility.has_collection(self.settings.milvus_collection_name):
                logger.warning(f"Collection does not exist: {self.settings.milvus_collection_name}")
                return 0

            collection = Collection(self.settings.milvus_collection_name)

            # Delete by expression (Milvus supports metadata filtering)
            # The metadata field in Milvus stores JSON, we need to filter by email_id
            expr = f'email_id == "{email_id}"'

            # First, query to see how many we're deleting
            collection.load()
            results = collection.query(expr=expr, output_fields=["id"])
            num_to_delete = len(results)

            if num_to_delete > 0:
                # Delete the entities
                pks = [result["id"] for result in results]
                collection.delete(expr=f'id in {pks}')
                logger.info(
                    f"Deleted documents from vector store",
                    email_id=email_id,
                    num_deleted=num_to_delete
                )
            else:
                logger.warning(f"No documents found for email_id: {email_id}")

            logger.log_workflow_step(
                step="vector_deletion_completed",
                email_id=email_id,
                status="success",
                details={"num_deleted": num_to_delete}
            )

            return num_to_delete

        except Exception as e:
            logger.error(
                f"Failed to delete documents from vector store",
                email_id=email_id,
                error=str(e)
            )
            raise

    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector collection"""
        try:
            connections.connect(
                alias="default",
                host=self.settings.milvus_host,
                port=str(self.settings.milvus_port)
            )

            if not utility.has_collection(self.settings.milvus_collection_name):
                return {
                    "collection_exists": False,
                    "total_entities": 0,
                }

            collection = Collection(self.settings.milvus_collection_name)
            collection.load()

            stats = {
                "collection_exists": True,
                "collection_name": self.settings.milvus_collection_name,
                "total_entities": collection.num_entities,
            }

            return stats

        except Exception as e:
            logger.error(f"Failed to get collection stats: {str(e)}")
            return {
                "collection_exists": False,
                "error": str(e),
            }

    def health_check(self) -> bool:
        """Check if Milvus connection is healthy"""
        try:
            connections.connect(
                alias="default",
                host=self.settings.milvus_host,
                port=str(self.settings.milvus_port)
            )
            return True
        except Exception as e:
            logger.error(f"Milvus health check failed: {str(e)}")
            return False
