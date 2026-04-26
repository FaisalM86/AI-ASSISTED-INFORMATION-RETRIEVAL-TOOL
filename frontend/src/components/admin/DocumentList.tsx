import { useState, useEffect, forwardRef, useImperativeHandle } from 'react';
import { adminService } from '../../services/api';
import type { DocumentType } from '../../types/document';
import LoadingSpinner from '../LoadingSpinner';
import ErrorMessage from '../ErrorMessage';

interface DocumentListProps {
  onPreprocess: (documentId: string) => void;
  onIndex: (documentId: string) => void;
  onViewStatus: (documentId: string) => void;
  onDelete: (document: DocumentType) => void;
}

export interface DocumentListRef {
  refresh: () => void;
}

const DocumentList = forwardRef<DocumentListRef, DocumentListProps>(({
  onPreprocess,
  onIndex,
  onViewStatus,
  onDelete
}, ref) => {
  const [documents, setDocuments] = useState<DocumentType[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [sourceFilter, setSourceFilter] = useState<string>('');
  const [statusFilter, setStatusFilter] = useState<string>('');
  const pageSize = 10;

  const fetchDocuments = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await adminService.getDocuments(
        page,
        pageSize,
        sourceFilter || undefined,
        statusFilter || undefined
      );
      setDocuments(response.items);
      setTotalPages(Math.ceil(response.total / pageSize));
    } catch (err: any) {
      setError(err.message || 'Failed to fetch documents');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, [page, sourceFilter, statusFilter]);

  // Expose refresh method to parent via ref
  useImperativeHandle(ref, () => ({
    refresh: fetchDocuments
  }));

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'uploaded': return '#6c757d';
      case 'processing': return '#ffc107';
      case 'indexed': return '#28a745';
      case 'failed': return '#dc3545';
      default: return '#6c757d';
    }
  };

  const getStatusBgColor = (status: string) => {
    switch (status) {
      case 'uploaded': return 'rgba(108, 117, 125, 0.1)';
      case 'processing': return 'rgba(255, 193, 7, 0.1)';
      case 'indexed': return 'rgba(40, 167, 69, 0.1)';
      case 'failed': return 'rgba(220, 53, 69, 0.1)';
      default: return 'rgba(108, 117, 125, 0.1)';
    }
  };

  if (loading && documents.length === 0) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center' }}>
        <LoadingSpinner size="lg" />
        <p style={{ marginTop: '1rem', color: 'var(--text-secondary)' }}>Loading documents...</p>
      </div>
    );
  }

  return (
    <div>
      {/* Filters */}
      <div style={{
        display: 'flex',
        gap: '1rem',
        marginBottom: '1.5rem',
        flexWrap: 'wrap'
      }}>
        <div style={{ flex: '1', minWidth: '200px' }}>
          <label htmlFor="source-filter" style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 600, fontSize: '0.9rem' }}>
            Filter by Source
          </label>
          <select
            id="source-filter"
            value={sourceFilter}
            onChange={(e) => { setSourceFilter(e.target.value); setPage(1); }}
            style={{
              width: '100%',
              padding: '0.5rem',
              border: '1px solid var(--border-color, #ced4da)',
              borderRadius: '6px',
              backgroundColor: 'var(--surface-color, white)'
            }}
          >
            <option value="">All Sources</option>
            <option value="lovdata">Lovdata</option>
            <option value="nokut">NOKUT</option>
          </select>
        </div>

        <div style={{ flex: '1', minWidth: '200px' }}>
          <label htmlFor="status-filter" style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 600, fontSize: '0.9rem' }}>
            Filter by Status
          </label>
          <select
            id="status-filter"
            value={statusFilter}
            onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }}
            style={{
              width: '100%',
              padding: '0.5rem',
              border: '1px solid var(--border-color, #ced4da)',
              borderRadius: '6px',
              backgroundColor: 'var(--surface-color, white)'
            }}
          >
            <option value="">All Statuses</option>
            <option value="uploaded">Uploaded</option>
            <option value="processing">Processing</option>
            <option value="indexed">Indexed</option>
            <option value="failed">Failed</option>
          </select>
        </div>
      </div>

      {error && <ErrorMessage message={error} onRetry={fetchDocuments} />}

      {documents.length === 0 && !loading ? (
        <div style={{
          padding: '3rem',
          textAlign: 'center',
          color: 'var(--text-secondary)',
          backgroundColor: 'rgba(0,0,0,0.02)',
          borderRadius: '8px'
        }}>
          <p style={{ fontSize: '1.1rem', margin: 0 }}>No documents uploaded yet.</p>
          <p style={{ fontSize: '0.9rem', marginTop: '0.5rem' }}>Upload your first document above.</p>
        </div>
      ) : null}

      {/* Document Table */}
      {documents.length > 0 && (
        <div style={{ overflowX: 'auto' }}>
          <table style={{
            width: '100%',
            borderCollapse: 'collapse',
            fontSize: '0.9rem'
          }}>
            <thead>
              <tr style={{ borderBottom: '2px solid var(--border-color, #dee2e6)' }}>
                <th style={{ padding: '0.75rem', textAlign: 'left', fontWeight: 600 }}>Title</th>
                <th style={{ padding: '0.75rem', textAlign: 'left', fontWeight: 600 }}>Source</th>
                <th style={{ padding: '0.75rem', textAlign: 'left', fontWeight: 600 }}>Status</th>
                <th style={{ padding: '0.75rem', textAlign: 'left', fontWeight: 600 }}>Publication Date</th>
                <th style={{ padding: '0.75rem', textAlign: 'left', fontWeight: 600 }}>Upload Date</th>
                <th style={{ padding: '0.75rem', textAlign: 'center', fontWeight: 600 }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {documents.map((doc) => (
                <tr key={doc.id} style={{ borderBottom: '1px solid var(--border-color, #e9ecef)' }}>
                  <td style={{ padding: '0.75rem', maxWidth: '250px' }}>
                    <div style={{ fontWeight: 500, marginBottom: '0.25rem' }}>{doc.title}</div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', fontFamily: 'monospace' }}>
                      ID: {doc.id.substring(0, 8)}...
                    </div>
                  </td>
                  <td style={{ padding: '0.75rem' }}>
                    <span style={{
                      padding: '0.25rem 0.5rem',
                      borderRadius: '4px',
                      fontSize: '0.8rem',
                      fontWeight: 600,
                      backgroundColor: doc.source === 'lovdata' ? '#e7f5ff' : '#fff9db',
                      color: doc.source === 'lovdata' ? '#1971c2' : '#e67700'
                    }}>
                      {doc.source.toUpperCase()}
                    </span>
                  </td>
                  <td style={{ padding: '0.75rem' }}>
                    <span style={{
                      padding: '0.25rem 0.5rem',
                      borderRadius: '4px',
                      fontSize: '0.8rem',
                      fontWeight: 600,
                      backgroundColor: getStatusBgColor(doc.status),
                      color: getStatusColor(doc.status)
                    }}>
                      {doc.status.toUpperCase()}
                    </span>
                  </td>
                  <td style={{ padding: '0.75rem', color: 'var(--text-secondary)' }}>
                    {doc.publication_date ? new Date(doc.publication_date).toLocaleDateString() : 'N/A'}
                  </td>
                  <td style={{ padding: '0.75rem', color: 'var(--text-secondary)' }}>
                    {new Date(doc.upload_date).toLocaleDateString()}
                  </td>
                  <td style={{ padding: '0.75rem' }}>
                    <div style={{ display: 'flex', gap: '0.5rem', justifyContent: 'center', flexWrap: 'wrap' }}>
                      {doc.status === 'uploaded' && (
                        <button
                          onClick={() => onPreprocess(doc.id)}
                          style={{
                            padding: '0.4rem 0.8rem',
                            fontSize: '0.8rem',
                            backgroundColor: '#17a2b8',
                            color: 'white',
                            border: 'none',
                            borderRadius: '4px',
                            cursor: 'pointer'
                          }}
                          title="Preprocess document"
                        >
                          Preprocess
                        </button>
                      )}
                      {(doc.status === 'uploaded' || doc.status === 'processing') && (
                        <button
                          onClick={() => onIndex(doc.id)}
                          style={{
                            padding: '0.4rem 0.8rem',
                            fontSize: '0.8rem',
                            backgroundColor: '#28a745',
                            color: 'white',
                            border: 'none',
                            borderRadius: '4px',
                            cursor: 'pointer'
                          }}
                          title="Index document"
                        >
                          Index
                        </button>
                      )}
                      <button
                        onClick={() => onViewStatus(doc.id)}
                        style={{
                          padding: '0.4rem 0.8rem',
                          fontSize: '0.8rem',
                          backgroundColor: '#6c757d',
                          color: 'white',
                          border: 'none',
                          borderRadius: '4px',
                          cursor: 'pointer'
                        }}
                        title="View indexing status"
                      >
                        Status
                      </button>
                      <button
                        onClick={() => onDelete(doc)}
                        style={{
                          padding: '0.4rem 0.8rem',
                          fontSize: '0.8rem',
                          backgroundColor: '#dc3545',
                          color: 'white',
                          border: 'none',
                          borderRadius: '4px',
                          cursor: 'pointer'
                        }}
                        title="Delete document"
                      >
                        Delete
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div style={{
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          gap: '1rem',
          marginTop: '1.5rem'
        }}>
          <button
            onClick={() => setPage(p => Math.max(1, p - 1))}
            disabled={page === 1 || loading}
            style={{
              padding: '0.5rem 1rem',
              backgroundColor: page === 1 ? '#e9ecef' : 'var(--primary-color, #228be6)',
              color: page === 1 ? '#6c757d' : 'white',
              border: 'none',
              borderRadius: '6px',
              cursor: page === 1 ? 'not-allowed' : 'pointer',
              fontWeight: 500
            }}
          >
            Previous
          </button>
          <span style={{ color: 'var(--text-secondary)', fontWeight: 500 }}>
            Page {page} of {totalPages}
          </span>
          <button
            onClick={() => setPage(p => Math.min(totalPages, p + 1))}
            disabled={page === totalPages || loading}
            style={{
              padding: '0.5rem 1rem',
              backgroundColor: page === totalPages ? '#e9ecef' : 'var(--primary-color, #228be6)',
              color: page === totalPages ? '#6c757d' : 'white',
              border: 'none',
              borderRadius: '6px',
              cursor: page === totalPages ? 'not-allowed' : 'pointer',
              fontWeight: 500
            }}
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
});

DocumentList.displayName = 'DocumentList';

export default DocumentList;

