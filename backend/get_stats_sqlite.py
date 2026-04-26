"""
Get dataset statistics from SQLite database (synchronous version)
"""
import sqlite3
import os

def get_dataset_statistics():
    """Get comprehensive dataset statistics from SQLite"""
    
    db_path = "rag_database.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Database file not found: {db_path}")
        return None
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("\n" + "="*60)
        print("DATASET STATISTICS (SQLite)")
        print("="*60 + "\n")
        
        # Count documents by source
        cursor.execute("SELECT COUNT(*) FROM documents WHERE source = 'lovdata'")
        lovdata_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM documents WHERE source = 'nokut'")
        nokut_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM documents")
        total_documents = cursor.fetchone()[0]
        
        # Count retrieval units (chunks)
        cursor.execute("SELECT COUNT(*) FROM retrieval_units")
        total_chunks = cursor.fetchone()[0]
        
        # Get indexed chunks
        cursor.execute("SELECT COUNT(*) FROM retrieval_units WHERE embedding_indexed = 1")
        indexed_chunks = cursor.fetchone()[0]
        
        # Calculate average chunk size
        cursor.execute("SELECT AVG(LENGTH(content)) FROM retrieval_units")
        avg_chunk_size = cursor.fetchone()[0] or 0
        
        # Get chunk size distribution
        cursor.execute("SELECT MIN(LENGTH(content)), MAX(LENGTH(content)) FROM retrieval_units")
        min_size, max_size = cursor.fetchone()
        min_size = min_size or 0
        max_size = max_size or 0
        
        # Get documents by status
        cursor.execute("SELECT status, COUNT(*) FROM documents GROUP BY status")
        status_counts = {row[0]: row[1] for row in cursor.fetchall()}
        
        print("📄 DOCUMENTS:")
        print(f"  Total documents: {total_documents}")
        print(f"  Lovdata documents: {lovdata_count}")
        print(f"  NOKUT documents: {nokut_count}")
        print(f"\n  By status:")
        for status, count in status_counts.items():
            print(f"    {status}: {count}")
        
        print(f"\n📦 CHUNKS (Retrieval Units):")
        print(f"  Total chunks: {total_chunks}")
        print(f"  Indexed chunks: {indexed_chunks}")
        print(f"  Not indexed: {total_chunks - indexed_chunks}")
        indexing_pct = (indexed_chunks / total_chunks * 100) if total_chunks else 0
        print(f"  Indexing progress: {indexing_pct:.1f}%")
        
        print(f"\n📏 CHUNK SIZE:")
        print(f"  Average: {int(avg_chunk_size)} characters")
        print(f"  Min: {min_size} characters")
        print(f"  Max: {max_size} characters")
        
        print("\n" + "="*60 + "\n")
        
        conn.close()
        
        return {
            "documents": {
                "total": total_documents,
                "lovdata": lovdata_count,
                "nokut": nokut_count,
                "by_status": status_counts,
            },
            "chunks": {
                "total": total_chunks,
                "indexed": indexed_chunks,
                "not_indexed": total_chunks - indexed_chunks,
                "indexing_percentage": indexing_pct,
            },
            "chunk_size": {
                "average_characters": int(avg_chunk_size),
                "min_characters": min_size,
                "max_characters": max_size,
            }
        }
        
    except sqlite3.Error as e:
        print(f"❌ SQLite error: {e}\n")
        print("="*60 + "\n")
        return None
    except Exception as e:
        print(f"❌ Error: {e}\n")
        print("="*60 + "\n")
        return None


if __name__ == "__main__":
    get_dataset_statistics()

