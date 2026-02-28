import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration."""
    
    # Application
    app_name: str = "CSV Processing API"
    debug: bool = True
    
    # File handling
    upload_dir: Path = Path(__file__).parent.parent / "uploads"
    processed_dir: Path = Path(__file__).parent.parent / "processed"
    chunk_size: int = 10000  # Number of rows per chunk
    max_upload_size: int = 5 * 1024 * 1024 * 1024  # 5GB
    
    # CORS
    cors_origins: list = ["http://localhost:5173", "http://localhost:3000"]
    
    # Processing
    allowed_extensions: set = {"csv"}
    
    def __init__(self, **data):
        super().__init__(**data)
        # Create directories if they don't exist
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
