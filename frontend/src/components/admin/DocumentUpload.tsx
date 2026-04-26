import React, { useState } from 'react';
import { adminService } from '../../services/api';
import LoadingSpinner from '../LoadingSpinner';
import ErrorMessage from '../ErrorMessage';

interface DocumentUploadProps {
  onUploadSuccess?: () => void;
}

const DocumentUpload: React.FC<DocumentUploadProps> = ({ onUploadSuccess }) => {
  const [file, setFile] = useState<File | null>(null);
  const [source, setSource] = useState<'lovdata' | 'nokut'>('lovdata');
  const [title, setTitle] = useState('');
  const [publicationDate, setPublicationDate] = useState('');
  const [metadata, setMetadata] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [validationError, setValidationError] = useState<string | null>(null);

  const validateFile = (selectedFile: File): string | null => {
    const allowedTypes = ['application/pdf', 'text/html'];
    const maxSize = 50 * 1024 * 1024; // 50MB

    if (!allowedTypes.includes(selectedFile.type)) {
      return 'Invalid file type. Only PDF and HTML files are allowed.';
    }

    if (selectedFile.size > maxSize) {
      return 'File size exceeds 50MB limit.';
    }

    return null;
  };

  const validateMetadata = (metadataStr: string): string | null => {
    if (!metadataStr.trim()) return null;

    try {
      JSON.parse(metadataStr);
      return null;
    } catch (e) {
      return 'Invalid JSON format in metadata field.';
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      const validationErr = validateFile(selectedFile);
      if (validationErr) {
        setValidationError(validationErr);
        setFile(null);
      } else {
        setValidationError(null);
        setFile(selectedFile);
      }
    }
  };

  const handleMetadataChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const value = e.target.value;
    setMetadata(value);

    if (value.trim()) {
      const validationErr = validateMetadata(value);
      setValidationError(validationErr);
    } else {
      setValidationError(null);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!file || !title.trim()) {
      setError('Please provide a file and title.');
      return;
    }

    if (validationError) {
      setError(validationError);
      return;
    }

    setLoading(true);
    setError(null);
    setSuccess(null);
    setUploadProgress(0);

    try {
      // Parse metadata JSON if provided
      let parsedMetadata: object | undefined = undefined;
      if (metadata.trim()) {
        parsedMetadata = JSON.parse(metadata);
      }

      // Simulate progress (in real implementation, use axios onUploadProgress)
      const progressInterval = setInterval(() => {
        setUploadProgress(prev => Math.min(prev + 10, 90));
      }, 200);

      const response = await adminService.uploadDocument(
        file,
        source,
        title.trim(),
        publicationDate || undefined,
        parsedMetadata
      );

      clearInterval(progressInterval);
      setUploadProgress(100);

      setSuccess(`Document uploaded successfully! Document ID: ${response.id || 'N/A'}`);

      // Clear form
      setFile(null);
      setTitle('');
      setPublicationDate('');
      setMetadata('');
      setUploadProgress(0);

      // Reset file input
      const fileInput = document.getElementById('file-input') as HTMLInputElement;
      if (fileInput) fileInput.value = '';

      if (onUploadSuccess) {
        onUploadSuccess();
      }
    } catch (err: any) {
      setError(err.message || 'Upload failed. Please try again.');
      setUploadProgress(0);
    } finally {
      setLoading(false);
    }
  };

  const isFormValid = file && title.trim() && !validationError && !loading;

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', borderRadius: '12px' }}>
      <form onSubmit={handleSubmit}>
        {/* File Input */}
        <div style={{ marginBottom: '1rem' }}>
          <label htmlFor="file-input" style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 600 }}>
            Document File <span style={{ color: '#dc3545' }}>*</span>
          </label>
          <input
            id="file-input"
            type="file"
            accept=".pdf,.html"
            onChange={handleFileChange}
            disabled={loading}
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid var(--border-color, #ced4da)',
              borderRadius: '8px',
              cursor: loading ? 'not-allowed' : 'pointer'
            }}
          />
          {file && (
            <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary, #6c757d)', marginTop: '0.25rem' }}>
              Selected: {file.name} ({(file.size / 1024 / 1024).toFixed(2)} MB)
            </p>
          )}
        </div>


        {/* Source Dropdown */}
        <div style={{ marginBottom: '1rem' }}>
          <label htmlFor="source-select" style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 600 }}>
            Source <span style={{ color: '#dc3545' }}>*</span>
          </label>
          <select
            id="source-select"
            value={source}
            onChange={(e) => setSource(e.target.value as 'lovdata' | 'nokut')}
            disabled={loading}
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid var(--border-color, #ced4da)',
              borderRadius: '8px',
              backgroundColor: 'var(--surface-color, white)',
              cursor: loading ? 'not-allowed' : 'pointer'
            }}
          >
            <option value="lovdata">Lovdata</option>
            <option value="nokut">NOKUT</option>
          </select>
        </div>

        {/* Title Input */}
        <div style={{ marginBottom: '1rem' }}>
          <label htmlFor="title-input" style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 600 }}>
            Document Title <span style={{ color: '#dc3545' }}>*</span>
          </label>
          <input
            id="title-input"
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            disabled={loading}
            placeholder="Enter document title"
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid var(--border-color, #ced4da)',
              borderRadius: '8px',
              backgroundColor: 'var(--surface-color, white)'
            }}
          />
        </div>

        {/* Publication Date Input */}
        <div style={{ marginBottom: '1rem' }}>
          <label htmlFor="date-input" style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 600 }}>
            Publication Date (Optional)
          </label>
          <input
            id="date-input"
            type="date"
            value={publicationDate}
            onChange={(e) => setPublicationDate(e.target.value)}
            disabled={loading}
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid var(--border-color, #ced4da)',
              borderRadius: '8px',
              backgroundColor: 'var(--surface-color, white)'
            }}
          />
        </div>

        {/* Metadata Textarea */}
        <div style={{ marginBottom: '1rem' }}>
          <label htmlFor="metadata-input" style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 600 }}>
            Metadata (Optional JSON)
          </label>
          <textarea
            id="metadata-input"
            value={metadata}
            onChange={handleMetadataChange}
            disabled={loading}
            placeholder='{"key": "value"}'
            rows={4}
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid var(--border-color, #ced4da)',
              borderRadius: '8px',
              backgroundColor: 'var(--surface-color, white)',
              fontFamily: 'monospace',
              fontSize: '0.9rem',
              resize: 'vertical'
            }}
          />
        </div>

        {/* Validation Error */}
        {validationError && (
          <div style={{ marginBottom: '1rem' }}>
            <ErrorMessage message={validationError} />
          </div>
        )}

        {/* Upload Progress */}
        {loading && uploadProgress > 0 && (
          <div style={{ marginBottom: '1rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
              <span style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>Uploading...</span>
              <span style={{ fontSize: '0.9rem', fontWeight: 600 }}>{uploadProgress}%</span>
            </div>
            <div style={{
              width: '100%',
              height: '8px',
              backgroundColor: '#e9ecef',
              borderRadius: '4px',
              overflow: 'hidden'
            }}>
              <div style={{
                width: `${uploadProgress}%`,
                height: '100%',
                backgroundColor: 'var(--primary-color, #228be6)',
                transition: 'width 0.3s ease'
              }} />
            </div>
          </div>
        )}

        {/* Error Message */}
        {error && (
          <div style={{ marginBottom: '1rem' }}>
            <ErrorMessage message={error} />
          </div>
        )}

        {/* Success Message */}
        {success && (
          <div style={{
            padding: '1rem',
            backgroundColor: 'rgba(40, 167, 69, 0.1)',
            border: '1px solid rgba(40, 167, 69, 0.3)',
            borderRadius: '8px',
            color: '#28a745',
            marginBottom: '1rem'
          }}>
            <p style={{ margin: 0, fontWeight: 500 }}>✓ {success}</p>
          </div>
        )}

        {/* Submit Button */}
        <button
          type="submit"
          disabled={!isFormValid}
          style={{
            width: '100%',
            padding: '0.75rem',
            backgroundColor: isFormValid ? 'var(--primary-color, #228be6)' : '#6c757d',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            fontSize: '1rem',
            fontWeight: 600,
            cursor: isFormValid ? 'pointer' : 'not-allowed',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: '0.5rem',
            opacity: isFormValid ? 1 : 0.6
          }}
        >
          {loading ? (
            <>
              <LoadingSpinner size="sm" />
              Uploading...
            </>
          ) : (
            'Upload Document'
          )}
        </button>
      </form>
    </div>
  );
};

export default DocumentUpload;
