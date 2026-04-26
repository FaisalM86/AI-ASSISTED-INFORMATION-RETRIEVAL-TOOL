from azure.storage.blob import BlobServiceClient
from typing import List
from ..config import settings
import uuid

class AzureBlobStorageService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AzureBlobStorageService, cls).__new__(cls)
            # Only initialize if connection string is provided
            if settings.AZURE_STORAGE_CONNECTION_STRING:
                cls._instance.blob_service_client = BlobServiceClient.from_connection_string(settings.AZURE_STORAGE_CONNECTION_STRING)
                cls._instance.container_name = settings.AZURE_STORAGE_CONTAINER_NAME
            else:
                cls._instance.blob_service_client = None
                cls._instance.container_name = None
        return cls._instance

    def upload_document(self, file_content: bytes, blob_name: str, container_name: str = None) -> str:
        if container_name is None:
            container_name = self.container_name
            
        blob_client = self.blob_service_client.get_blob_client(container=container_name, blob=blob_name)
        blob_client.upload_blob(file_content, overwrite=True)
        return blob_client.url

    def download_document(self, blob_name: str, container_name: str = None) -> bytes:
        if container_name is None:
            container_name = self.container_name

        blob_client = self.blob_service_client.get_blob_client(container=container_name, blob=blob_name)
        return blob_client.download_blob().readall()

    def delete_document(self, blob_name: str, container_name: str = None):
        if container_name is None:
            container_name = self.container_name

        blob_client = self.blob_service_client.get_blob_client(container=container_name, blob=blob_name)
        blob_client.delete_blob()

    def list_documents(self, container_name: str = None) -> List[str]:
        if container_name is None:
            container_name = self.container_name

        container_client = self.blob_service_client.get_container_client(container_name)
        return [blob.name for blob in container_client.list_blobs()]

azure_storage_service = AzureBlobStorageService()

async def fetch_extracted_text_from_blob(document):
    """
    Try to fetch the extracted text for a document from blob storage.
    Assumes the extracted text is stored as a blob with a similar name to the document's blob_storage_path, ending with '_extracted.txt'.
    """
    # Derive the extracted text blob name
    import os
    base, ext = os.path.splitext(document.blob_storage_path)
    extracted_blob_name = f"{base}_extracted.txt"
    try:
        text_bytes = azure_storage_service.download_document(extracted_blob_name)
        return text_bytes.decode("utf-8")
    except Exception as e:
        raise RuntimeError(f"Failed to fetch extracted text from blob: {str(e)}")
