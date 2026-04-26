"""
Script to get dataset statistics from the database
"""
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import async_session_maker
from app.models.document import Document, DocumentSource
from app.models.retrieval_unit import RetrievalUnit


async def get_dataset_statistics():
    """Get comprehensive dataset statistics"""
    
    async with async_session_maker() as db:
        # Count documents by source
        lovdata_count = await db.scalar(
            select(func.count(Document.id)).where(Document.source == DocumentSource.LOVDATA)
        )
        
        nokut_count = await db.scalar(
            select(func.count(Document.id)).where(Document.source == DocumentSource.NOKUT)
        )
        
        total_documents = await db.scalar(select(func.count(Document.id)))
        
        # Count retrieval units (chunks)
        total_chunks = await db.scalar(select(func.count(RetrievalUnit.id)))
        
        # Get indexed chunks
        indexed_chunks = await db.scalar(
            select(func.count(RetrievalUnit.id)).where(RetrievalUnit.embedding_indexed == True)
        )
        
        # Calculate average chunk size
        result = await db.execute(
            select(func.avg(func.length(RetrievalUnit.content)))
        )
        avg_chunk_size = result.scalar()
        
        # Get chunk size distribution
        result = await db.execute(
            select(
                func.min(func.length(RetrievalUnit.content)).label('min_size'),
                func.max(func.length(RetrievalUnit.content)).label('max_size'),
            )
        )
        size_stats = result.first()
        
        # Get documents by status
        result = await db.execute(
            select(Document.status, func.count(Document.id))
            .group_by(Document.status)
        )
        status_counts = {row[0].value: row[1] for row in result}
        
        stats = {
            "documents": {
                "total": total_documents or 0,
                "lovdata": lovdata_count or 0,
                "nokut": nokut_count or 0,
                "by_status": status_counts,
            },
            "chunks": {
                "total": total_chunks or 0,
                "indexed": indexed_chunks or 0,
                "not_indexed": (total_chunks or 0) - (indexed_chunks or 0),
                "indexing_percentage": (indexed_chunks / total_chunks * 100) if total_chunks else 0,
            },
            "chunk_size": {
                "average_characters": int(avg_chunk_size) if avg_chunk_size else 0,
                "min_characters": size_stats.min_size if size_stats and size_stats.min_size else 0,
                "max_characters": size_stats.max_size if size_stats and size_stats.max_size else 0,
            }
        }
        
        return stats


async def main():
    """Main function to print dataset statistics"""
    print("\n" + "="*60)
    print("DATASET STATISTICS")
    print("="*60 + "\n")

    try:
        stats = await get_dataset_statistics()

        print("📄 DOCUMENTS:")
        print(f"  Total documents: {stats['documents']['total']}")
        print(f"  Lovdata documents: {stats['documents']['lovdata']}")
        print(f"  NOKUT documents: {stats['documents']['nokut']}")
        print(f"\n  By status:")
        for status, count in stats['documents']['by_status'].items():
            print(f"    {status}: {count}")

        print(f"\n📦 CHUNKS (Retrieval Units):")
        print(f"  Total chunks: {stats['chunks']['total']}")
        print(f"  Indexed chunks: {stats['chunks']['indexed']}")
        print(f"  Not indexed: {stats['chunks']['not_indexed']}")
        print(f"  Indexing progress: {stats['chunks']['indexing_percentage']:.1f}%")

        print(f"\n📏 CHUNK SIZE:")
        print(f"  Average: {stats['chunk_size']['average_characters']} characters")
        print(f"  Min: {stats['chunk_size']['min_characters']} characters")
        print(f"  Max: {stats['chunk_size']['max_characters']} characters")

        print("\n" + "="*60 + "\n")

        return stats

    except Exception as e:
        print(f"❌ Error connecting to database: {str(e)}\n")
        print("⚠️  Database connection failed!")
        print("\nPossible solutions:")
        print("  1. Make sure the backend server is running")
        print("  2. Check your .env file has correct DATABASE_URL")
        print("  3. Verify Supabase database is accessible")
        print("\nAlternatively, you can use configuration values from settings")
        print("for your essay instead of actual database statistics.\n")
        print("="*60 + "\n")
        return None


if __name__ == "__main__":
    asyncio.run(main())

