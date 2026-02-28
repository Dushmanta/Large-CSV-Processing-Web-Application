import logging
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from app.models import UploadResponse, StatusResponse, ProcessingStatus, ErrorResponse
from app.services.file_service import FileService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["upload"])


@router.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...), background_tasks: BackgroundTasks = BackgroundTasks()):
    """
    Upload a CSV file and start processing.
    
    - Streams file upload in chunks
    - Generates UUID file_id
    - Starts background processing
    """
    try:
        # Validate file type
        if not file.filename.endswith('.csv'):
            raise HTTPException(
                status_code=400,
                detail="Only CSV files are allowed"
            )
        
        # Save the file
        file_id, filepath = await FileService.save_uploaded_file(file, file.filename)
        
        # Start processing in background
        background_tasks.add_task(FileService.start_processing, file_id)
        
        return UploadResponse(
            file_id=file_id,
            filename=file.filename,
            status=ProcessingStatus.UPLOADED,
            message="File uploaded successfully and processing started"
        )
        
    except ValueError as ve:
        logger.error(f"Validation error: {ve}")
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail="Failed to upload file")


@router.get("/status/{file_id}", response_model=StatusResponse)
async def get_status(file_id: str):
    """
    Get processing status of a file.
    
    Returns current status, progress percentage, and stats
    """
    try:
        status = FileService.get_file_status(file_id)
        
        if not status:
            raise HTTPException(status_code=404, detail="File not found")
        
        return StatusResponse(
            file_id=status["file_id"],
            filename=status["original_filename"],
            status=status["status"],
            progress=status.get("progress", 0),
            processed_rows=status.get("processed_rows", 0),
            total_rows=status.get("total_rows"),
            error_message=status.get("error_message"),
            download_url=status.get("download_url")
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Status error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get file status")


@router.get("/download/{file_id}")
async def download_file(file_id: str):
    """
    Download processed CSV file.
    
    Only available after processing is completed
    """
    try:
        status = FileService.get_file_status(file_id)
        
        if not status:
            raise HTTPException(status_code=404, detail="File not found")
        
        if status["status"] != ProcessingStatus.COMPLETED:
            raise HTTPException(
                status_code=400,
                detail=f"File is still {status['status']}. Download available after completion."
            )
        
        file_path = FileService.get_download_file(file_id)
        
        if not file_path:
            raise HTTPException(status_code=404, detail="Processed file not found")
        
        return FileResponse(
            path=file_path,
            filename=f"processed_{status['filename']}",
            media_type='text/csv'
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Download error: {e}")
        raise HTTPException(status_code=500, detail="Failed to download file")


@router.delete("/cleanup/{file_id}")
async def cleanup(file_id: str):
    """
    Clean up uploaded file and remove from registry.
    
    This deletes both uploaded and processed files
    """
    try:
        success = FileService.cleanup_file(file_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="File not found")
        
        return {"message": "File cleaned up successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Cleanup error: {e}")
        raise HTTPException(status_code=500, detail="Failed to cleanup file")


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
