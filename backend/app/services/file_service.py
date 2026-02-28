import os
import uuid
import logging
from pathlib import Path
from typing import Dict, Optional, Tuple
from datetime import datetime
import aiofiles
from app.config import settings
from app.models import ProcessingStatus
from app.processor import CSVProcessor

logger = logging.getLogger(__name__)

# In-memory storage for file metadata and status
# In production, use Redis or a database
file_registry: Dict[str, Dict] = {}


class FileService:
    """Handles file upload, storage, and processing status management."""
    
    @staticmethod
    async def save_uploaded_file(file, filename: str) -> Tuple[str, str]:
        """
        Save uploaded file with streaming to avoid memory issues.
        
        Args:
            file: Uploaded file object
            filename: Original filename
            
        Returns:
            Tuple of (file_id, saved_filepath)
        """
        file_id = str(uuid.uuid4())
        file_extension = Path(filename).suffix.lower()
        
        # Validate file extension
        if file_extension not in [f".{ext}" for ext in settings.allowed_extensions]:
            raise ValueError(f"File type {file_extension} not allowed. Allowed: {settings.allowed_extensions}")
        
        # Create unique filename to avoid conflicts
        saved_filename = f"{file_id}_{filename}"
        filepath = settings.upload_dir / saved_filename
        
        try:
            # Stream file to disk in chunks
            async with aiofiles.open(filepath, 'wb') as f:
                while chunk := await file.read(1024 * 1024):  # 1MB chunks
                    await f.write(chunk)
            
            # Register file in registry
            file_registry[file_id] = {
                "file_id": file_id,
                "original_filename": filename,
                "saved_filename": saved_filename,
                "filepath": str(filepath),
                "status": ProcessingStatus.UPLOADED,
                "uploaded_at": datetime.now().isoformat(),
                "progress": 0,
                "processed_rows": 0,
                "total_rows": 0,
                "error_message": None,
                "processed_file": None,
            }
            
            logger.info(f"File saved: {file_id} - {filename}")
            return file_id, str(filepath)
            
        except Exception as e:
            logger.error(f"Error saving file {filename}: {e}")
            # Clean up partial file
            if filepath.exists():
                filepath.unlink()
            raise
    
    @staticmethod
    def start_processing(file_id: str) -> bool:
        """Start background processing of a file."""
        if file_id not in file_registry:
            logger.error(f"File ID not found: {file_id}")
            return False
        
        metadata = file_registry[file_id]
        metadata["status"] = ProcessingStatus.PROCESSING
        
        # In production, send to queue (Celery, RabbitMQ, etc.)
        # For now, we'll do synchronous processing
        filepath = metadata["filepath"]
        
        try:
            processor = CSVProcessor(filepath)
            
            # Validate file first
            if not processor.validate_csv():
                metadata["status"] = ProcessingStatus.FAILED
                metadata["error_message"] = "Invalid CSV format"
                logger.error(f"CSV validation failed for {file_id}")
                return False
            
            # Get total rows for progress
            metadata["total_rows"] = processor.get_total_rows()
            
            # Process the file
            success, error_msg, stats = processor.process()
            
            if success:
                metadata["status"] = ProcessingStatus.COMPLETED
                metadata["progress"] = 100
                metadata["processed_rows"] = stats.get("processed_rows", 0)
                metadata["processed_file"] = processor.get_output_file()
                logger.info(f"Processing completed for {file_id}: {stats}")
                return True
            else:
                metadata["status"] = ProcessingStatus.FAILED
                metadata["error_message"] = error_msg or "Processing failed"
                logger.error(f"Processing failed for {file_id}: {error_msg}")
                return False
                
        except Exception as e:
            metadata["status"] = ProcessingStatus.FAILED
            metadata["error_message"] = str(e)
            logger.error(f"Error processing file {file_id}: {e}")
            return False
    
    @staticmethod
    def get_file_status(file_id: str) -> Optional[Dict]:
        """Get current status of a file."""
        if file_id not in file_registry:
            logger.warning(f"File ID not found: {file_id}")
            return None
        
        metadata = file_registry[file_id].copy()
        
        # Clean up file path for response
        if metadata["processed_file"]:
            metadata["download_url"] = f"/api/download/{file_id}"
        
        # Remove internal file path from response
        metadata.pop("filepath", None)
        metadata.pop("saved_filename", None)
        
        return metadata
    
    @staticmethod
    def get_download_file(file_id: str) -> Optional[Path]:
        """Get processed file for download."""
        if file_id not in file_registry:
            return None
        
        processed_file = file_registry[file_id].get("processed_file")
        if processed_file and isinstance(processed_file, Path):
            return processed_file
        
        return None
    
    @staticmethod
    def cleanup_file(file_id: str) -> bool:
        """Clean up uploaded file."""
        if file_id not in file_registry:
            return False
        
        try:
            metadata = file_registry[file_id]
            filepath = Path(metadata["filepath"])
            
            if filepath.exists():
                filepath.unlink()
                logger.info(f"Deleted file: {file_id}")
            
            del file_registry[file_id]
            return True
            
        except Exception as e:
            logger.error(f"Error cleaning up file {file_id}: {e}")
            return False
