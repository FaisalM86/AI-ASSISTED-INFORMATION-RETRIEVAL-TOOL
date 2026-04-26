"""
Local File Storage Service - FREE alternative for SQLite setup
Perfect for university projects with limited budget
"""
from ..config import settings
import logging
import os
from pathlib import Path
import shutil

logger = logging.getLogger(__name__)


class LocalStorageService:
    """
    Local File Storage Service for document management
    Completely FREE - stores files on local filesystem
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(LocalStorageService, cls).__new__(cls)
            cls._instance.storage_path = Path(settings.LOCAL_STORAGE_PATH)
            cls._instance.storage_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Local storage initialized at: {cls._instance.storage_path}")
        return cls._instance

    def upload_document(self, file_content: bytes, blob_name: str) -> str:
        """
        Save document to local filesystem
        
        Args:
            file_content: File content as bytes
            blob_name: Name/path for the file in storage
            
        Returns:
            Local file path
        """
        try:
            logger.info(f"Saving document: {blob_name}")
            
            file_path = self.storage_path / blob_name
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'wb') as f:
                f.write(file_content)
            
            logger.info(f"Document saved successfully: {file_path}")
            return str(file_path)
            
        except Exception as e:
            logger.error(f"Failed to save document {blob_name}: {str(e)}")
            raise RuntimeError(f"Failed to save document: {str(e)}")

    def download_document(self, blob_name: str) -> bytes:
        """
        Read document from local filesystem
        
        Args:
            blob_name: Name/path of the file in storage
            
        Returns:
            File content as bytes
        """
        try:
            logger.info(f"Reading document: {blob_name}")
            
            file_path = self.storage_path / blob_name
            
            if not file_path.exists():
                raise FileNotFoundError(f"Document not found: {blob_name}")
            
            with open(file_path, 'rb') as f:
                content = f.read()
            
            logger.info(f"Document read successfully: {blob_name}")
            return content
            
        except Exception as e:
            logger.error(f"Failed to read document {blob_name}: {str(e)}")
            raise RuntimeError(f"Failed to read document: {str(e)}")

    def delete_document(self, blob_name: str) -> bool:
        """
        Delete document from local filesystem
        
        Args:
            blob_name: Name/path of the file in storage
            
        Returns:
            True if deleted successfully
        """
        try:
            logger.info(f"Deleting document: {blob_name}")
            
            file_path = self.storage_path / blob_name
            
            if file_path.exists():
                file_path.unlink()
                logger.info(f"Document deleted successfully: {blob_name}")
                return True
            else:
                logger.warning(f"Document not found for deletion: {blob_name}")
                return False
            
        except Exception as e:
            logger.error(f"Failed to delete document {blob_name}: {str(e)}")
            raise RuntimeError(f"Failed to delete document: {str(e)}")

    def list_documents(self, prefix: str = "") -> list[str]:
        """
        List all documents in storage
        
        Args:
            prefix: Optional prefix to filter documents
            
        Returns:
            List of document names
        """
        try:
            search_path = self.storage_path / prefix if prefix else self.storage_path
            
            if not search_path.exists():
                return []
            
            documents = []
            for file_path in search_path.rglob("*"):
                if file_path.is_file():
                    relative_path = file_path.relative_to(self.storage_path)
                    documents.append(str(relative_path))
            
            return documents
            
        except Exception as e:
            logger.error(f"Failed to list documents: {str(e)}")
            return []


# Singleton instance
local_storage_service = LocalStorageService()


# Helper function for backward compatibility
def fetch_extracted_text_from_local_storage(blob_name: str) -> str:
    """
    Fetch extracted text from local storage
    
    Args:
        blob_name: Name of the text file in storage
        
    Returns:
        Extracted text content
    """
    try:
        content = local_storage_service.download_document(blob_name)
        return content.decode('utf-8')
    except Exception as e:
        logger.error(f"Failed to fetch text from {blob_name}: {str(e)}")
        raise

