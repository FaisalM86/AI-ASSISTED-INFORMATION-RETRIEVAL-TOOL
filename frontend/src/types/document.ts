export interface AdminDocument {
  id: string;
  source: 'lovdata' | 'nokut';
  title: string;
  publication_date: string;
  upload_date: string;
  status: 'uploaded' | 'processing' | 'indexed' | 'failed';
  metadata: Record<string, any>;
}

// Export DocumentType as the main type
export type DocumentType = AdminDocument;

export interface IndexingResult {
  document_id: string;
  total_units: number;
  indexed_units: number;
  failed_units: number;
  errors: string[];
  message?: string;
}

export interface IndexingStatus {
  document_id: string;
  total_units: number;
  indexed_units: number;
  percentage_complete: number;
  status: 'not_started' | 'in_progress' | 'completed' | 'failed';
}

export interface ReindexingResult {
  total_documents: number;
  successful_documents: number;
  failed_documents: number;
  total_units_indexed: number;
  errors: Record<string, string[]>;
}

export interface DocumentListResponse {
  items: AdminDocument[];
  total: number;
  page: number;
  size: number;
}

export interface DocumentUploadMetadata {
  source: 'lovdata' | 'nokut';
  title: string;
  publication_date?: string;
  metadata?: Record<string, any>;
}
