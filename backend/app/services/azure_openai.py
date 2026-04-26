from openai import AzureOpenAI
from typing import List
from ..config import settings
import time

class AzureOpenAIService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AzureOpenAIService, cls).__new__(cls)

            # Debug: Print configuration on initialization
            print("=" * 80)
            print("🔧 AZURE OPENAI SERVICE INITIALIZATION")
            print("=" * 80)
            print(f"Endpoint: {settings.AZURE_OPENAI_ENDPOINT}")
            print(f"API Key: {settings.AZURE_OPENAI_API_KEY[:10]}...{settings.AZURE_OPENAI_API_KEY[-4:]}")
            print(f"Embedding Deployment: {settings.AZURE_OPENAI_EMBEDDING_DEPLOYMENT}")
            print(f"Chat Deployment: {settings.AZURE_OPENAI_CHAT_DEPLOYMENT}")
            print(f"API Version: 2024-08-01-preview")
            print("=" * 80)

            cls._instance.client = AzureOpenAI(
                api_key=settings.AZURE_OPENAI_API_KEY,
                api_version="2024-08-01-preview",
                azure_endpoint=settings.AZURE_OPENAI_ENDPOINT
            )
        return cls._instance

    def get_embedding(self, text: str, model: str = None) -> List[float]:
        if model is None:
            model = settings.AZURE_OPENAI_EMBEDDING_DEPLOYMENT

        # Debug: Print what model is being used
        print(f"🔍 DEBUG: Calling embedding with model: {model}")
        print(f"🔍 DEBUG: Endpoint: {settings.AZURE_OPENAI_ENDPOINT}")
        print(f"🔍 DEBUG: API Version: 2024-08-01-preview")

        response = self.client.embeddings.create(input=[text], model=model)
        return response.data[0].embedding

    def get_embeddings_batch(self, texts: List[str], model: str = None) -> List[List[float]]:
        """
        Generate embeddings for a batch of texts in a single API call.

        Args:
            texts: List of text strings to embed
            model: Optional model name (defaults to configured embedding deployment)

        Returns:
            List of embedding vectors in the same order as input texts
        """
        if model is None:
            model = settings.AZURE_OPENAI_EMBEDDING_DEPLOYMENT

        # Debug: Print what model is being used
        print(f"🔍 DEBUG: Calling batch embedding with model: {model}")
        print(f"🔍 DEBUG: Batch size: {len(texts)}")

        response = self.client.embeddings.create(input=texts, model=model)
        # Return embeddings in order (response.data is already sorted by index)
        return [item.embedding for item in response.data]

    def get_chat_completion(self, messages: List[dict], model: str = None) -> str:
        if model is None:
            model = settings.AZURE_OPENAI_CHAT_DEPLOYMENT
            
        response = self.client.chat.completions.create(
            model=model,
            messages=messages
        )
        return response.choices[0].message.content

    def detect_language(self, text: str) -> str:
        messages = [
            {"role": "system", "content": "You are a helpful assistant. Detect the language of the following text and return only the language name (e.g., 'English' or 'Norwegian')."},
            {"role": "user", "content": text}
        ]
        return self.get_chat_completion(messages)

azure_openai_service = AzureOpenAIService()
