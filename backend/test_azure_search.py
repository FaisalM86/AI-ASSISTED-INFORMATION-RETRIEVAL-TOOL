"""
Quick test script to check Azure Cognitive Search index
"""
import os
from dotenv import load_dotenv
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient

# Load environment variables
load_dotenv()

# Get configuration
search_endpoint = os.getenv("AZURE_SEARCH_ENDPOINT")
search_key = os.getenv("AZURE_SEARCH_API_KEY")
index_name = os.getenv("AZURE_SEARCH_INDEX_NAME")

print(f"🔍 Testing Azure Cognitive Search")
print(f"Endpoint: {search_endpoint}")
print(f"Index: {index_name}")
print("-" * 50)

try:
    # Create search client
    search_client = SearchClient(
        endpoint=search_endpoint,
        index_name=index_name,
        credential=AzureKeyCredential(search_key)
    )
    
    # Try to get document count
    print("\n📊 Checking index statistics...")
    results = search_client.search(search_text="*", include_total_count=True)
    
    print(f"✅ Total documents in index: {results.get_count()}")
    
    # Get a few sample documents
    print("\n📄 Sample documents:")
    count = 0
    for result in results:
        if count >= 3:
            break
        print(f"\nDocument {count + 1}:")
        print(f"  ID: {result.get('id', 'N/A')}")
        print(f"  Document ID: {result.get('document_id', 'N/A')}")
        print(f"  Text preview: {result.get('text', 'N/A')[:100]}...")
        count += 1
    
    if count == 0:
        print("⚠️  No documents found in the index!")
        print("\nThis means:")
        print("1. The index exists but is empty")
        print("2. Documents were not successfully uploaded during indexing")
        print("3. Check the backend logs for indexing errors")
    
except Exception as e:
    print(f"❌ Error: {str(e)}")
    print("\nPossible issues:")
    print("1. Index doesn't exist yet")
    print("2. Wrong endpoint or API key")
    print("3. Network connectivity issue")

print("\n" + "=" * 50)

