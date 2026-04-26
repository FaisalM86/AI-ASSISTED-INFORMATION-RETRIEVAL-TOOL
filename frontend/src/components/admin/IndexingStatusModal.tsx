import React, { useState, useEffect } from 'react';
import { adminService } from '../../services/api';
import type { IndexingStatus } from '../../types/document';
import LoadingSpinner from '../LoadingSpinner';
import ErrorMessage from '../ErrorMessage';

interface IndexingStatusModalProps {
  documentId: string;
  onClose: () => void;
}

const IndexingStatusModal: React.FC<IndexingStatusModalProps> = ({ documentId, onClose }) => {
  const [status, setStatus] = useState<IndexingStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchStatus = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await adminService.getIndexingStatus(documentId);
      setStatus(response);
    } catch (err: any) {
      setError(err.message || 'Failed to fetch indexing status');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStatus();
  }, [documentId]);

  // Auto-refresh every 5 seconds if status is in_progress
  useEffect(() => {
    if (status?.status === 'in_progress') {
      const interval = setInterval(() => {
        fetchStatus();
      }, 5000);

      return () => clearInterval(interval);
    }
  }, [status?.status]);

  const handleBackdropClick = (e: React.MouseEvent) => {
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  const getStatusColor = (statusValue: string) => {
    switch (statusValue) {
      case 'not_started': return '#6c757d';
      case 'in_progress': return '#ffc107';
      case 'completed': return '#28a745';
      case 'failed': return '#dc3545';
      default: return '#6c757d';
    }
  };

  const getStatusBgColor = (statusValue: string) => {
    switch (statusValue) {
      case 'not_started': return 'rgba(108, 117, 125, 0.1)';
      case 'in_progress': return 'rgba(255, 193, 7, 0.1)';
      case 'completed': return 'rgba(40, 167, 69, 0.1)';
      case 'failed': return 'rgba(220, 53, 69, 0.1)';
      default: return 'rgba(108, 117, 125, 0.1)';
    }
  };

  return (
    <div
      onClick={handleBackdropClick}
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        backgroundColor: 'rgba(0, 0, 0, 0.5)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: 1000,
        padding: '1rem'
      }}
    >
      <div
        className="glass-panel"
        style={{
          maxWidth: '600px',
          width: '100%',
          padding: '2rem',
          borderRadius: '12px',
          backgroundColor: 'var(--surface-color, white)',
          boxShadow: '0 10px 40px rgba(0, 0, 0, 0.2)'
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
          <h3 style={{ margin: 0 }}>Indexing Status</h3>
          <button
            onClick={onClose}
            style={{
              background: 'transparent',
              border: 'none',
              fontSize: '1.5rem',
              cursor: 'pointer',
              color: 'var(--text-secondary)',
              padding: '0',
              lineHeight: 1
            }}
            title="Close"
          >
            ×
          </button>
        </div>

        {loading && !status ? (
          <div style={{ padding: '2rem', textAlign: 'center' }}>
            <LoadingSpinner size="lg" />
            <p style={{ marginTop: '1rem', color: 'var(--text-secondary)' }}>Loading status...</p>
          </div>
        ) : error ? (
          <ErrorMessage message={error} onRetry={fetchStatus} />
        ) : status ? (
          <div>
            <div style={{ marginBottom: '1.5rem' }}>
              <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.25rem' }}>
                Document ID
              </div>
              <div style={{ fontFamily: 'monospace', fontSize: '0.9rem', wordBreak: 'break-all' }}>
                {status.document_id}
              </div>
            </div>

            <div style={{ marginBottom: '1.5rem' }}>
              <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
                Indexing Status
              </div>
              <span style={{
                padding: '0.5rem 1rem',
                borderRadius: '6px',
                fontSize: '0.9rem',
                fontWeight: 600,
                backgroundColor: getStatusBgColor(status.status),
                color: getStatusColor(status.status),
                display: 'inline-block'
              }}>
                {status.status.toUpperCase().replace('_', ' ')}
              </span>
              {status.status === 'not_started' && (
                <div style={{
                  marginTop: '0.5rem',
                  fontSize: '0.85rem',
                  color: '#6c757d',
                  fontStyle: 'italic'
                }}>
                  Click the "Index" button to start generating embeddings
                </div>
              )}
            </div>

            <div style={{ marginBottom: '1.5rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Progress</span>
                <span style={{ fontSize: '0.9rem', fontWeight: 600 }}>
                  {Math.round(status.percentage_complete)}%
                </span>
              </div>
              <div style={{
                width: '100%',
                height: '12px',
                backgroundColor: '#e9ecef',
                borderRadius: '6px',
                overflow: 'hidden'
              }}>
                <div style={{
                  width: `${status.percentage_complete}%`,
                  height: '100%',
                  backgroundColor: getStatusColor(status.status),
                  transition: 'width 0.5s ease'
                }} />
              </div>
            </div>

            <div style={{
              display: 'grid',
              gridTemplateColumns: '1fr 1fr',
              gap: '1rem',
              marginBottom: '1.5rem'
            }}>
              <div style={{
                padding: '1rem',
                backgroundColor: 'rgba(0, 0, 0, 0.02)',
                borderRadius: '8px'
              }}>
                <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.25rem' }}>
                  Total Units
                </div>
                <div style={{ fontSize: '1.5rem', fontWeight: 600 }}>
                  {status.total_units}
                </div>
              </div>
              <div style={{
                padding: '1rem',
                backgroundColor: 'rgba(0, 0, 0, 0.02)',
                borderRadius: '8px'
              }}>
                <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.25rem' }}>
                  Indexed Units
                </div>
                <div style={{ fontSize: '1.5rem', fontWeight: 600, color: '#28a745' }}>
                  {status.indexed_units}
                </div>
              </div>
            </div>

            {status.status === 'in_progress' && (
              <div style={{
                padding: '1rem',
                backgroundColor: 'rgba(255, 193, 7, 0.1)',
                border: '1px solid rgba(255, 193, 7, 0.3)',
                borderRadius: '8px',
                marginBottom: '1rem',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem'
              }}>
                <LoadingSpinner size="sm" />
                <span style={{ fontSize: '0.9rem', color: '#856404' }}>
                  Auto-refreshing every 5 seconds...
                </span>
              </div>
            )}

            <div style={{ display: 'flex', gap: '0.75rem' }}>
              <button
                onClick={fetchStatus}
                disabled={loading}
                style={{
                  flex: 1,
                  padding: '0.75rem',
                  backgroundColor: 'var(--primary-color, #228be6)',
                  color: 'white',
                  border: 'none',
                  borderRadius: '8px',
                  fontSize: '1rem',
                  fontWeight: 600,
                  cursor: loading ? 'not-allowed' : 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '0.5rem',
                  opacity: loading ? 0.6 : 1
                }}
              >
                {loading ? (
                  <>
                    <LoadingSpinner size="sm" />
                    Refreshing...
                  </>
                ) : (
                  'Refresh Status'
                )}
              </button>
              <button
                onClick={onClose}
                style={{
                  flex: 1,
                  padding: '0.75rem',
                  backgroundColor: '#6c757d',
                  color: 'white',
                  border: 'none',
                  borderRadius: '8px',
                  fontSize: '1rem',
                  fontWeight: 600,
                  cursor: 'pointer'
                }}
              >
                Close
              </button>
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
};

export default IndexingStatusModal;