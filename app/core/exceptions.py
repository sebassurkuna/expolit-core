from typing import Any, Dict, Optional
import uuid
from datetime import datetime


class SMEScoringException(Exception):
    """Base exception for SME Scoring application."""
    
    def __init__(
        self,
        message: str,
        error_code: str = "GENERIC_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        self.timestamp = datetime.utcnow()
        self.error_id = str(uuid.uuid4())
        super().__init__(self.message)


class DataIngestionError(SMEScoringException):
    """Exception raised during data ingestion process."""
    pass


class FinancialAnalysisError(SMEScoringException):
    """Exception raised during financial analysis."""
    pass


class ReputationAnalysisError(SMEScoringException):
    """Exception raised during reputation analysis."""
    pass


class ScoringError(SMEScoringException):
    """Exception raised during scoring calculation."""
    pass


class SimulationError(SMEScoringException):
    """Exception raised during simulation process."""
    pass


class LLMError(SMEScoringException):
    """Exception raised during LLM interactions."""
    pass


class ScrapingError(SMEScoringException):
    """Exception raised during web scraping."""
    pass


class DatabaseError(SMEScoringException):
    """Exception raised during database operations."""
    pass


class AuthenticationError(SMEScoringException):
    """Exception raised during authentication."""
    pass


class RateLimitError(SMEScoringException):
    """Exception raised when rate limit is exceeded."""
    pass
