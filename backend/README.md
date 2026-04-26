# Backend API

## Setup

1. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up environment variables:
   Copy `.env.example` to `.env` and fill in values.

## Database

1. Initialize database:
   ```bash
   alembic upgrade head
   ```

## Running

```bash
uvicorn app.main:app --reload
```

## Query API

The Query API provides intelligent search capabilities for Norwegian educational regulations using hybrid search (semantic vectors + lexical matching).

### Endpoint: POST /api/query/ask

Process a user query and retrieve relevant citations from indexed documents. Optionally generate citation-grounded RAG answers.

**Request Body:**
```json
{
  "query": "Hva sier § 3 første ledd om studiepoeng?",
  "language": "no",  // Optional: "en" or "no" (auto-detected if omitted)
  "top_k": 5,  // Optional: 1-20, default 5
  "use_hybrid": true,  // Optional: true for hybrid search, false for semantic only
  "generate_answer": false  // Optional: true to generate RAG answer, default false
}
```

**Response (retrieval only):**
```json
{
  "query": "Hva sier § 3 første ledd om studiepoeng?",
  "normalized_query": "hva sier § 3 1. ledd om studiepoeng?",
  "citations": [
    {
      "paragraph_id": "uuid-here",
      "content": "Text content of the paragraph...",
      "section_reference": "§ 3 1. ledd",
      "document_title": "Forskrift om studier...",
      "source": "lovdata",
      "publication_date": "2024-01-15T10:00:00Z",
      "relevance_score": 0.95
    }
  ],
  "query_language_detected": "no",
  "total_results": 5
}
```

**Response (with RAG answer):**
```json
{
  "query": "What are bachelor degree requirements?",
  "normalized_query": "what are bachelor degree requirements?",
  "citations": [...],
  "query_language_detected": "en",
  "total_results": 5,
  "rag_answer": {
    "answer": "According to Norwegian regulations, bachelor degrees require 180 credits [para_123]. The degree must have breadth and academic coherence [para_456].",
    "citations_used": [
      {
        "paragraph_id": "para_123",
        "section_reference": "§ 3-1",
        "confidence": 0.95
      }
    ],
    "citation_validation_errors": [],
    "is_grounded": true,
    "confidence_score": 0.87,
    "generation_metadata": {
      "model": "gpt-4",
      "total_tokens": 650
    }
  }
}
```

**Features:**

- **Language Detection**: Automatically detects if query is English or Norwegian
- **Norwegian Normalization**: Converts legal patterns (§, ledd, ordinals, Roman numerals)
  - "første ledd" → "1. ledd"
  - "andre kapittel" → "2. kapittel"
  - "paragraf 3" → "§ 3"
- **Hybrid Search**: Combines semantic vectors (OpenAI embeddings) with Norwegian lexical matching
- **Deduplication**: Removes duplicate paragraph results
- **Ranked Results**: Sorted by relevance score (0-1)
- **RAG Answer Generation**: Optionally generates citation-grounded answers in English
  - Strict citation validation: all references must match retrieved content
  - Automatic extraction and validation of paragraph citations
  - Quality assessment and confidence scoring
  - Rejects uncited or hallucinated information

**Example Queries:**

```bash
# Norwegian query with legal patterns
curl -X POST http://localhost:8000/api/query/ask \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Hva er kravene i § 7 første ledd?",
    "top_k": 5
  }'

# English query
curl -X POST http://localhost:8000/api/query/ask \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the requirements for study credits?",
    "language": "en",
    "top_k": 10
  }'

# Semantic-only search (no lexical matching)
curl -X POST http://localhost:8000/api/query/ask \
  -H "Content-Type: application/json" \
  -d '{
    "query": "bachelor degree requirements",
    "use_hybrid": false
  }'

# With RAG answer generation
curl -X POST http://localhost:8000/api/query/ask \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the credit requirements for bachelor degrees?",
    "language": "en",
    "top_k": 5,
    "generate_answer": true
  }'
```

**Error Codes:**

- `400 Bad Request`: Invalid input (empty query, invalid top_k, invalid language)
- `500 Internal Server Error`: Service failure (embedding generation, search)

**Search Modes:**

1. **Hybrid Search (default)**: Combines vector similarity with Norwegian lexical matching using Azure Cognitive Search's `no.lucene` analyzer. Best for Norwegian legal terminology.

2. **Semantic Search**: Pure vector similarity search. Better for conceptual queries that don't match exact legal terms.

### Endpoint: GET /api/query/history

Get user's query history (placeholder for future implementation).

**Response:**
```json
{
  "items": []
}
```
