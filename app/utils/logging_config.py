import logging
import sys
from typing import Any
import json
from datetime import datetime


class StructuredLogger:
    """Structured logger for tracking workflow and metrics"""

    def __init__(self, name: str, level: str = "INFO"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, level.upper()))

        # Console handler with custom formatting
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(getattr(logging, level.upper()))

        # Custom formatter
        formatter = logging.Formatter(
            fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        handler.setFormatter(formatter)

        if not self.logger.handlers:
            self.logger.addHandler(handler)

    def log_workflow_step(self, step: str, email_id: str, status: str, details: dict = None):
        """Log a workflow step with structured data"""
        log_data = {
            "timestamp": datetime.now().isoformat(),
            "workflow_step": step,
            "email_id": email_id,
            "status": status,
        }
        if details:
            log_data.update(details)

        self.logger.info(f"WORKFLOW: {json.dumps(log_data)}")

    def log_indexing_metrics(self, email_id: str, metrics: dict):
        """Log indexing operation metrics"""
        log_data = {
            "timestamp": datetime.now().isoformat(),
            "operation": "indexing",
            "email_id": email_id,
            "metrics": metrics,
        }
        self.logger.info(f"METRICS: {json.dumps(log_data)}")

    def log_query_metrics(self, query: str, metrics: dict):
        """Log query operation metrics"""
        log_data = {
            "timestamp": datetime.now().isoformat(),
            "operation": "query",
            "query": query[:100],  # Truncate long queries
            "metrics": metrics,
        }
        self.logger.info(f"METRICS: {json.dumps(log_data)}")

    def info(self, message: str, **kwargs):
        """Standard info log"""
        if kwargs:
            message = f"{message} - {json.dumps(kwargs)}"
        self.logger.info(message)

    def error(self, message: str, **kwargs):
        """Standard error log"""
        if kwargs:
            message = f"{message} - {json.dumps(kwargs)}"
        self.logger.error(message)

    def warning(self, message: str, **kwargs):
        """Standard warning log"""
        if kwargs:
            message = f"{message} - {json.dumps(kwargs)}"
        self.logger.warning(message)


def get_logger(name: str, level: str = "INFO") -> StructuredLogger:
    """Get a structured logger instance"""
    return StructuredLogger(name, level)
