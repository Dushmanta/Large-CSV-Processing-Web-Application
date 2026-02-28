from pydantic import BaseModel
from typing import Optional
from enum import Enum


class ProcessingStatus(str, Enum):
    """File processing status enum."""
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class UploadResponse(BaseModel):
    """Response model for file upload."""
    file_id: str
    filename: str
    status: ProcessingStatus
    message: str


class StatusResponse(BaseModel):
    """Response model for status query."""
    file_id: str
    filename: str
    status: ProcessingStatus
    progress: int
    processed_rows: int
    total_rows: Optional[int] = None
    error_message: Optional[str] = None
    download_url: Optional[str] = None


class ProcessingStats(BaseModel):
    """Statistics about processed file."""
    total_rows: int
    processed_rows: int
    filtered_rows: int
    validation_errors: int


class ErrorResponse(BaseModel):
    """Error response model."""
    detail: str
    error_code: str
