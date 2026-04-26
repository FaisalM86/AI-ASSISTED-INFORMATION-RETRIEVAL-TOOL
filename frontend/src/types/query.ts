export interface Citation {
  paragraph_id: string;
  content: string;
  source: string;
  section_reference: string;
  document_title?: string;
  publication_date?: string;
  relevance_score?: number;
}

export interface RAGAnswer {
  answer: string;
  citations_used: Array<{
    paragraph_id: string;
    section_reference: string;
    confidence: number;
  }>;
  is_grounded: boolean;
  confidence_score: number;
}

export interface QueryRequest {
  query: string;
  language?: 'en' | 'no';
  top_k?: number;
  use_hybrid?: boolean;
  generate_answer?: boolean;
}

export interface QueryResponse {
  query: string;
  normalized_query?: string;
  citations: Citation[];
  query_language_detected: string;
  total_results: number;
  rag_answer?: RAGAnswer;
}
