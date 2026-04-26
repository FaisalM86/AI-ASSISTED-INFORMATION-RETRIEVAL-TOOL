import React, { useState, useEffect } from 'react';
import { adminService } from '../../services/api';
import type { DocumentType } from '../../types/document';
import LoadingSpinner from '../LoadingSpinner';
import ErrorMessage from '../ErrorMessage';

const PreprocessingTrigger: React.FC = () => {
  const [documents, setDocuments] = useState<DocumentType[]>([]);
  const [selectedDocId, setSelectedDocId] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<any>(null);

  useEffect(() => {
    fetchUploadedDocuments();
  }, []);

  const fetchUploadedDocuments = async () => {
    try {
      const response = await adminService.getDocuments(1, 100, undefined, 'uploaded');
      setDocuments(response.items);
    } catch (err: any) {
      console.error('Failed to fetch documents:', err);
    }
  };

  const handlePreprocess = async () => {
    if (!selectedDocId) {
      setError('Please select a document');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await adminService.preprocessDocument(selectedDocId);
      setResult(response);
      // Clear selection and refresh document list after preprocessing
      setSelectedDocId('');
      await fetchUploadedDocuments();
    } catch (err: any) {
      setError(err.message || 'Preprocessing failed');
    } finally {
      setLoading(false);
    }
  };

  // Add periodic refresh to catch newly uploaded documents
  useEffect(() => {
    const intervalId = setInterval(() => {
      fetchUploadedDocuments();
    }, 5000); // Refresh every 5 seconds

    return () => clearInterval(intervalId);
  }, []);

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', borderRadius: '12px' }}>
      <h3 style={{ marginTop: 0, marginBottom: '1rem' }}>Trigger Preprocessing</h3>
      
      <div style={{ marginBottom: '1rem' }}>
        <label htmlFor="doc-select" style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 600 }}>
          Select Document (Uploaded Status Only)
        </label>
        <select
          id="doc-select"
          value={selectedDocId}
          onChange={(e) => setSelectedDocId(e.target.value)}
          disabled={loading || documents.length === 0}
          style={{
            width: '100%',
            padding: '0.75rem',
            border: '1px solid var(--border-color, #ced4da)',
            borderRadius: '8px',
            backgroundColor: 'var(--surface-color, white)',
            cursor: loading || documents.length === 0 ? 'not-allowed' : 'pointer'
          }}
        >
          <option value="">-- Select a document --</option>
          {documents.map((doc) => (
            <option key={doc.id} value={doc.id}>
              {doc.title} ({doc.source})
            </option>
          ))}
        </select>
        {documents.length === 0 && (
          <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
            No documents with "uploaded" status available.
          </p>
        )}
      </div>

      <button
        onClick={handlePreprocess}
        disabled={!selectedDocId || loading}
        style={{
          width: '100%',
          padding: '0.75rem',
          backgroundColor: selectedDocId && !loading ? '#17a2b8' : '#6c757d',
          color: 'white',
          border: 'none',
          borderRadius: '8px',
          fontSize: '1rem',
          fontWeight: 600,
          cursor: selectedDocId && !loading ? 'pointer' : 'not-allowed',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '0.5rem',
          opacity: selectedDocId && !loading ? 1 : 0.6
        }}
      >
        {loading ? (
          <>
            <LoadingSpinner size="sm" />
            Processing...
          </>
        ) : (
          'Start Preprocessing'
        )}
      </button>

      {error && (
        <div style={{ marginTop: '1rem' }}>
          <ErrorMessage message={error} />
        </div>
      )}

      {result && (
        <div style={{
          marginTop: '1rem',
          padding: '1rem',
          backgroundColor: 'rgba(40, 167, 69, 0.1)',
          border: '1px solid rgba(40, 167, 69, 0.3)',
          borderRadius: '8px',
          color: '#28a745'
        }}>
          <p style={{ margin: 0, fontWeight: 600, marginBottom: '0.5rem' }}>✓ Preprocessing Complete</p>
          {result.segments_created !== undefined && (
            <p style={{ margin: 0, fontSize: '0.9rem' }}>
              Created {result.segments_created} segments
            </p>
          )}
          {result.message && (
            <p style={{ margin: 0, fontSize: '0.9rem', marginTop: '0.25rem' }}>
              {result.message}
            </p>
          )}
        </div>
      )}
    </div>
  );
};

export default PreprocessingTrigger;

