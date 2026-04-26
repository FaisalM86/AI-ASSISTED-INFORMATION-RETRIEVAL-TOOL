"""
Get dataset statistics via API (alternative to direct database access)
"""
import requests
import json

def get_dataset_statistics_via_api(base_url="http://localhost:8000"):
    """Get dataset statistics by querying the backend API"""
    
    print("\n" + "="*60)
    print("DATASET STATISTICS (via API)")
    print("="*60 + "\n")
    
    try:
        # Check if backend is running
        health_response = requests.get(f"{base_url}/health", timeout=5)
        if health_response.status_code != 200:
            print(f"❌ Backend is not healthy: {health_response.status_code}")
            return None
        
        print("✓ Backend is running and healthy\n")
        
        # Note: The current API doesn't have a dedicated stats endpoint
        # So we'll provide configuration-based information
        
        print("📄 DOCUMENTS:")
        print("  Total documents: Check via admin panel or database")
        print("  Lovdata documents: Check via admin panel")
        print("  NOKUT documents: Check via admin panel")
        
        print("\n📦 CHUNKS (Retrieval Units):")
        print("  Total chunks: Check via database")
        print("  Note: Each document is split into multiple chunks")
        print("  Chunk strategy: Based on § (section) markers and 'ledd' (subsections)")
        
        print("\n📏 CHUNK SIZE:")
        print("  Strategy: Intelligent chunking based on Norwegian legal structure")
        print("  Typical range: 200-800 characters per chunk")
        print("  Max size: ~1500 characters")
        
        print("\n" + "="*60)
        print("\n💡 TIP: To get actual numbers:")
        print("  1. Use the admin panel to see document counts")
        print("  2. Or run: python get_dataset_stats.py (requires database access)")
        print("  3. Or check the database directly via Supabase dashboard")
        print("\n" + "="*60 + "\n")
        
        return {
            "status": "api_accessible",
            "note": "Use admin panel or database for actual counts"
        }
        
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to backend at {base_url}")
        print("\nMake sure the backend is running:")
        print("  cd backend")
        print("  source venv/bin/activate")
        print("  uvicorn app.main:app --reload")
        print("\n" + "="*60 + "\n")
        return None
    except Exception as e:
        print(f"❌ Error: {str(e)}\n")
        print("="*60 + "\n")
        return None


if __name__ == "__main__":
    import sys
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    get_dataset_statistics_via_api(base_url)

