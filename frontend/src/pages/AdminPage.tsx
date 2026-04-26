import React, { useState, useRef } from 'react';
import DocumentUpload from '../components/admin/DocumentUpload';
import DocumentList from '../components/admin/DocumentList';
import PreprocessingTrigger from '../components/admin/PreprocessingTrigger';
import ReindexingTrigger from '../components/admin/ReindexingTrigger';
import DeleteConfirmationDialog from '../components/admin/DeleteConfirmationDialog';
import IndexingStatusModal from '../components/admin/IndexingStatusModal';
import type { DocumentType } from '../types/document';
import { adminService } from '../services/api';

const AdminPage: React.FC = () => {
  // State for modals
  const [deleteDocument, setDeleteDocument] = useState<DocumentType | null>(null);
  const [statusDocumentId, setStatusDocumentId] = useState<string | null>(null);

  // State for notifications
  const [notification, setNotification] = useState<{ type: 'success' | 'error', message: string } | null>(null);

  // Ref to trigger document list refresh
  const documentListRef = useRef<{ refresh: () => void } | null>(null);

  const handleUploadSuccess = () => {
    // Refresh document list after successful upload
    if (documentListRef.current) {
      documentListRef.current.refresh();
    }
  };

  const handlePreprocess = async (documentId: string) => {
    try {
      const result = await adminService.preprocessDocument(documentId);

      // Show success notification
      setNotification({
        type: 'success',
        message: `Preprocessing completed! Created ${result.segments || 0} segments.`
      });

      // Auto-hide notification after 5 seconds
      setTimeout(() => setNotification(null), 5000);

      // Refresh document list after preprocessing
      if (documentListRef.current) {
        documentListRef.current.refresh();
      }
    } catch (err: any) {
      console.error('Failed to preprocess document:', err.message || err);

      // Show error notification
      setNotification({
        type: 'error',
        message: `Preprocessing failed: ${err.message || 'Unknown error'}`
      });

      // Auto-hide notification after 8 seconds
      setTimeout(() => setNotification(null), 8000);
    }
  };

  const handleIndex = async (documentId: string) => {
    // Show loading notification
    setNotification({
      type: 'success',
      message: 'Starting indexing process... Please wait.'
    });

    try {
      const result = await adminService.indexDocument(documentId);

      // Check if indexing actually succeeded
      if (result.indexed_units > 0) {
        setNotification({
          type: 'success',
          message: `Indexing completed! Successfully indexed ${result.indexed_units} of ${result.total_units} units.`
        });
      } else if (result.total_units === 0) {
        setNotification({
          type: 'error',
          message: 'No retrieval units found to index. Please preprocess the document first.'
        });
      } else {
        setNotification({
          type: 'error',
          message: `Indexing completed but no units were indexed. ${result.failed_units} failed.`
        });
      }

      // Auto-hide notification after 5 seconds
      setTimeout(() => setNotification(null), 5000);

      // Show indexing status modal
      setStatusDocumentId(documentId);

      // Refresh document list
      if (documentListRef.current) {
        documentListRef.current.refresh();
      }
    } catch (err: any) {
      console.error('Failed to index document:', err);

      // Parse error message
      let errorMessage = 'Unknown error';
      if (err.response?.data?.detail) {
        errorMessage = err.response.data.detail;
      } else if (err.message) {
        errorMessage = err.message;
      }

      setNotification({
        type: 'error',
        message: `Indexing failed: ${errorMessage}`
      });

      // Auto-hide notification after 10 seconds for errors
      setTimeout(() => setNotification(null), 10000);
    }
  };

  const handleViewStatus = (documentId: string) => {
    setStatusDocumentId(documentId);
  };

  const handleDelete = (document: DocumentType) => {
    setDeleteDocument(document);
  };

  const handleDeleteSuccess = () => {
    // Refresh document list after successful deletion
    if (documentListRef.current) {
      documentListRef.current.refresh();
    }
  };

  return (
    <div style={{
      maxWidth: '1400px',
      margin: '0 auto',
      padding: '2rem',
      minHeight: '100vh'
    }}>
      {/* Notification Banner */}
      {notification && (
        <div style={{
          position: 'fixed',
          top: '20px',
          right: '20px',
          zIndex: 1000,
          padding: '1rem 1.5rem',
          borderRadius: '8px',
          backgroundColor: notification.type === 'success' ? '#d3f9d8' : '#ffe3e3',
          color: notification.type === 'success' ? '#2b8a3e' : '#c92a2a',
          boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem',
          maxWidth: '400px',
          animation: 'slideIn 0.3s ease-out'
        }}>
          <span style={{ fontSize: '1.2rem' }}>
            {notification.type === 'success' ? '✓' : '⚠'}
          </span>
          <span style={{ fontWeight: 500 }}>{notification.message}</span>
          <button
            onClick={() => setNotification(null)}
            style={{
              marginLeft: 'auto',
              background: 'transparent',
              border: 'none',
              color: 'inherit',
              cursor: 'pointer',
              fontSize: '1.2rem',
              padding: '0 0.25rem'
            }}
          >
            ×
          </button>
        </div>
      )}

      <h1 style={{
        marginBottom: '2rem',
        fontSize: '2.5rem',
        fontWeight: 700,
        background: 'linear-gradient(135deg, var(--primary-color, #228be6) 0%, var(--secondary-color, #15aabf) 100%)',
        WebkitBackgroundClip: 'text',
        WebkitTextFillColor: 'transparent',
        backgroundClip: 'text'
      }}>
        Admin Dashboard
      </h1>

      {/* Upload Document Section */}
      <section className="glass-panel" style={{
        marginBottom: '2rem',
        padding: '1.5rem',
        borderRadius: '12px'
      }}>
        <h2 style={{
          marginTop: 0,
          marginBottom: '1.5rem',
          fontSize: '1.5rem',
          fontWeight: 600
        }}>
          Upload Document
        </h2>
        <DocumentUpload onUploadSuccess={handleUploadSuccess} />
      </section>

      {/* Document Management Section */}
      <section className="glass-panel" style={{
        marginBottom: '2rem',
        padding: '1.5rem',
        borderRadius: '12px'
      }}>
        <h2 style={{
          marginTop: 0,
          marginBottom: '0.5rem',
          fontSize: '1.5rem',
          fontWeight: 600
        }}>
          Document Management
        </h2>
        <div style={{
          padding: '0.75rem 1rem',
          backgroundColor: 'rgba(34, 139, 230, 0.1)',
          border: '1px solid rgba(34, 139, 230, 0.3)',
          borderRadius: '8px',
          marginBottom: '1.5rem',
          fontSize: '0.9rem',
          lineHeight: '1.6'
        }}>
          <strong>Workflow:</strong>
          <ol style={{ margin: '0.5rem 0 0 0', paddingLeft: '1.5rem' }}>
            <li><strong>Upload</strong> → Status: UPLOADED</li>
            <li><strong>Preprocess</strong> (blue button) → Status: PROCESSING (creates text segments)</li>
            <li><strong>Index</strong> (green button) → Status: INDEXED (generates embeddings for search)</li>
          </ol>
        </div>
        <DocumentList
          ref={documentListRef}
          onPreprocess={handlePreprocess}
          onIndex={handleIndex}
          onViewStatus={handleViewStatus}
          onDelete={handleDelete}
        />
      </section>

      {/* Preprocessing Section */}
      <section className="glass-panel" style={{
        marginBottom: '2rem',
        padding: '1.5rem',
        borderRadius: '12px'
      }}>
        <h2 style={{
          marginTop: 0,
          marginBottom: '1.5rem',
          fontSize: '1.5rem',
          fontWeight: 600
        }}>
          Bulk Preprocessing
        </h2>
        <p style={{ fontSize: '0.9rem', color: '#6c757d', marginTop: 0 }}>
          Tip: You can also preprocess individual documents using the "Preprocess" button in the document table above.
        </p>
        <PreprocessingTrigger />
      </section>

      {/* Bulk Reindexing Section */}
      <section className="glass-panel" style={{
        marginBottom: '2rem',
        padding: '1.5rem',
        borderRadius: '12px'
      }}>
        <h2 style={{
          marginTop: 0,
          marginBottom: '1.5rem',
          fontSize: '1.5rem',
          fontWeight: 600
        }}>
          Bulk Reindexing
        </h2>
        <ReindexingTrigger />
      </section>

      {/* Modals */}
      {deleteDocument && (
        <DeleteConfirmationDialog
          document={deleteDocument}
          onClose={() => setDeleteDocument(null)}
          onSuccess={handleDeleteSuccess}
        />
      )}

      {statusDocumentId && (
        <IndexingStatusModal
          documentId={statusDocumentId}
          onClose={() => setStatusDocumentId(null)}
        />
      )}
    </div>
  );
};

export default AdminPage;
