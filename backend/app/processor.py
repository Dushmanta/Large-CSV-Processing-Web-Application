import pandas as pd
import logging
from pathlib import Path
from typing import Optional, Dict, Any
from app.config import settings

logger = logging.getLogger(__name__)


class CSVProcessor:
    """Handles CSV file processing with chunk-based approach."""
    
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self.processed_file_path = None
        self.total_rows = 0
        self.processed_rows = 0
        self.error_count = 0
        self.stats = {
            "total_rows": 0,
            "processed_rows": 0,
            "filtered_rows": 0,
            "validation_errors": 0,
        }
    
    def validate_csv(self) -> bool:
        """Validate if file is a valid CSV."""
        try:
            # Read first few rows to validate
            df = pd.read_csv(self.file_path, nrows=100)
            return len(df) > 0
        except Exception as e:
            logger.error(f"CSV validation failed: {e}")
            return False
    
    def get_total_rows(self) -> int:
        """Count total rows in CSV file."""
        try:
            df = pd.read_csv(self.file_path)
            return len(df)
        except Exception as e:
            logger.error(f"Error counting rows: {e}")
            return 0
    
    def process(self) -> tuple[bool, Optional[str], Dict[str, Any]]:
        """
        Process CSV file in chunks.
        
        Returns:
            Tuple of (success, error_message, stats)
        """
        try:
            # Get total rows for progress tracking
            self.total_rows = self.get_total_rows()
            if self.total_rows == 0:
                return False, "File is empty or unreadable", self.stats
            
            # Prepare output file
            output_filename = f"processed_{self.file_path.stem}.csv"
            self.processed_file_path = settings.processed_dir / output_filename
            
            processed_data = []
            chunk_count = 0
            
            # Process file in chunks
            for chunk in pd.read_csv(self.file_path, chunksize=settings.chunk_size):
                chunk_count += 1
                logger.info(f"Processing chunk {chunk_count}")
                
                try:
                    # Data validation
                    chunk = self._validate_chunk(chunk)
                    
                    # Data filtering and processing
                    chunk = self._filter_chunk(chunk)
                    
                    # Collect processed rows
                    processed_data.append(chunk)
                    self.processed_rows += len(chunk)
                    
                except Exception as e:
                    logger.error(f"Error processing chunk {chunk_count}: {e}")
                    self.error_count += 1
                    continue
            
            # Combine all chunks and save
            if processed_data:
                result_df = pd.concat(processed_data, ignore_index=True)
                result_df.to_csv(self.processed_file_path, index=False)
                
                self.stats = {
                    "total_rows": self.total_rows,
                    "processed_rows": len(result_df),
                    "filtered_rows": self.total_rows - len(result_df),
                    "validation_errors": self.error_count,
                }
                
                logger.info(f"Processing completed: {self.stats}")
                return True, None, self.stats
            else:
                return False, "No rows were processed successfully", self.stats
                
        except Exception as e:
            logger.error(f"Critical error during processing: {e}")
            return False, str(e), self.stats
    
    def _validate_chunk(self, chunk: pd.DataFrame) -> pd.DataFrame:
        """Validate and clean chunk data."""
        # Remove rows with all NaN values
        chunk = chunk.dropna(how='all')
        
        # Remove duplicate rows
        chunk = chunk.drop_duplicates()
        
        return chunk
    
    def _filter_chunk(self, chunk: pd.DataFrame) -> pd.DataFrame:
        """Filter chunk data based on business logic."""
        # Example: Remove rows with missing critical values
        # Customize based on your CSV structure
        critical_columns = chunk.columns.tolist()
        
        if critical_columns:
            # Keep only rows where at least one column is not null
            chunk = chunk.dropna(subset=critical_columns, how='all')
        
        return chunk
    
    def get_output_file(self) -> Optional[Path]:
        """Get path to processed output file."""
        if self.processed_file_path and self.processed_file_path.exists():
            return self.processed_file_path
        return None
