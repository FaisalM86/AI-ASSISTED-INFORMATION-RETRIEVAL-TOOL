import React, { useState } from 'react';
import { adminService } from '../../services/api';
import type { DocumentType } from '../../types/document';
import LoadingSpinner from '../LoadingSpinner';
import ErrorMessage from '../ErrorMessage';

interface DeleteConfirmationDialogProps {
  document: DocumentType;
  onClose: () => void;
  onSuccess: () => void;
}

const DeleteConfirmationDialog: React.FC<DeleteConfirmationDialogProps> = ({
  document,
  onClose,
  onSuccess
}) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleDelete = async () => {
    setLoading(true);
    setError(null);

    try {
      await adminService.deleteDocument(document.id);
      onSuccess();
      onClose();
    } catch (err: any) {
      setError(err.message || 'Failed to delete document');
    } finally {
      setLoading(false);
    }
  };

  const handleBackdropClick = (e: React.MouseEvent) => {
    if (e.target === e.currentTarget && !loading) {
      onClose();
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
          maxWidth: '500px',
          width: '100%',
          padding: '2rem',
          borderRadius: '12px',
          backgroundColor: 'var(--surface-color, white)',
          boxShadow: '0 10px 40px rgba(0, 0, 0, 0.2)'
        }}
      >
        <h3 style={{ marginTop: 0, marginBottom: '1rem', color: '#dc3545' }}>
          ⚠️ Confirm Deletion
        </h3>

        <div style={{ marginBottom: '1.5rem' }}>
          <p style={{ margin: 0, marginBottom: '1rem', fontSize: '0.95rem' }}>
            Are you sure you want to delete this document?
          </p>

          <div style={{
            padding: '1rem',
            backgroundColor: 'rgba(0, 0, 0, 0.02)',
            borderRadius: '8px',
            marginBottom: '1rem'
          }}>
            <div style={{ marginBottom: '0.5rem' }}>
              <strong>Title:</strong> {document.title}
            </div>
            <div style={{ marginBottom: '0.5rem' }}>
              <strong>Source:</strong> {document.source.toUpperCase()}
            </div>
            <div style={{ fontSize: '0.85rem', fontFamily: 'monospace', color: 'var(--text-secondary)' }}>
              <strong>ID:</strong> {document.id}
            </div>
          </div>

          <div style={{
            padding: '1rem',
            backgroundColor: 'rgba(220, 53, 69, 0.1)',
            border: '1px solid rgba(220, 53, 69, 0.3)',
            borderRadius: '8px',
            color: '#dc3545'
          }}>
            <p style={{ margin: 0, fontSize: '0.9rem', fontWeight: 500 }}>
              ⚠️ This action cannot be undone. The document and all associated data will be permanently deleted.
            </p>
          </div>
        </div>

        {error && (
          <div style={{ marginBottom: '1rem' }}>
            <ErrorMessage message={error} />
          </div>
        )}

        <div style={{ display: 'flex', gap: '0.75rem' }}>
          <button
            onClick={onClose}
            disabled={loading}
            style={{
              flex: 1,
              padding: '0.75rem',
              backgroundColor: '#6c757d',
              color: 'white',
              border: 'none',
              borderRadius: '8px',
              fontSize: '1rem',
              fontWeight: 600,
              cursor: loading ? 'not-allowed' : 'pointer',
              opacity: loading ? 0.6 : 1
            }}
          >
            Cancel
          </button>
          <button
            onClick={handleDelete}
            disabled={loading}
            style={{
              flex: 1,
              padding: '0.75rem',
              backgroundColor: '#dc3545',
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
                Deleting...
              </>
            ) : (
              'Delete'
            )}
          </button>
        </div>
      </div>
    </div>
  );
};

export default DeleteConfirmationDialog;

