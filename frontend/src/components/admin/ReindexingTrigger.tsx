import React, { useState } from 'react';
import { adminService } from '../../services/api';
import type { ReindexingResult } from '../../types/document';
import LoadingSpinner from '../LoadingSpinner';
import ErrorMessage from '../ErrorMessage';

const ReindexingTrigger: React.FC = () => {
  const [sourceFilter, setSourceFilter] = useState<string>('');
  const [forceReindex, setForceReindex] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ReindexingResult | null>(null);
  const [showConfirmation, setShowConfirmation] = useState(false);
  const [expandErrors, setExpandErrors] = useState(false);

  const handleStartReindex = () => {
    setShowConfirmation(true);
  };

  const handleConfirmReindex = async () => {
    setShowConfirmation(false);
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await adminService.reindexDocuments(
        sourceFilter || undefined,
        forceReindex
      );
      setResult(response);
    } catch (err: any) {
      setError(err.message || 'Reindexing failed');
    } finally {
      setLoading(false);
    }
  };

  const handleCancelReindex = () => {
    setShowConfirmation(false);
  };

  const hasErrors = result && Object.keys(result.errors).length > 0;

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', borderRadius: '12px' }}>
      <h3 style={{ marginTop: 0, marginBottom: '1rem' }}>Bulk Reindexing</h3>

      <div style={{ marginBottom: '1rem' }}>
        <label htmlFor="reindex-source" style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 600 }}>
          Source Filter
        </label>
        <select
          id="reindex-source"
          value={sourceFilter}
          onChange={(e) => setSourceFilter(e.target.value)}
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
          <option value="">All Sources</option>
          <option value="lovdata">Lovdata</option>
          <option value="nokut">NOKUT</option>
        </select>
      </div>

      <div style={{ marginBottom: '1.5rem' }}>
        <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', cursor: 'pointer' }}>
          <input
            type="checkbox"
            checked={forceReindex}
            onChange={(e) => setForceReindex(e.target.checked)}
            disabled={loading}
            style={{ cursor: loading ? 'not-allowed' : 'pointer' }}
          />
          <span style={{ fontWeight: 600 }}>Force Reindex</span>
        </label>
        <p style={{
          fontSize: '0.85rem',
          color: forceReindex ? '#dc3545' : 'var(--text-secondary)',
          marginTop: '0.25rem',
          marginLeft: '1.5rem'
        }}>
          {forceReindex
            ? '⚠️ Warning: This will reindex already-indexed documents'
            : 'Only reindex documents that are not already indexed'}
        </p>
      </div>

      {!showConfirmation ? (
        <button
          onClick={handleStartReindex}
          disabled={loading}
          style={{
            width: '100%',
            padding: '0.75rem',
            backgroundColor: loading ? '#6c757d' : '#ffc107',
            color: '#000',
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
              Reindexing...
            </>
          ) : (
            'Start Reindexing'
          )}
        </button>
      ) : (
        <div style={{
          padding: '1rem',
          backgroundColor: 'rgba(255, 193, 7, 0.1)',
          border: '1px solid rgba(255, 193, 7, 0.3)',
          borderRadius: '8px',
          marginBottom: '1rem'
        }}>
          <p style={{ margin: 0, fontWeight: 600, marginBottom: '0.5rem' }}>
            ⚠️ Confirm Reindexing
          </p>
          <p style={{ margin: 0, fontSize: '0.9rem', marginBottom: '1rem' }}>
            This will reindex {sourceFilter ? sourceFilter.toUpperCase() : 'all'} documents
            {forceReindex ? ' (including already-indexed documents)' : ''}. Continue?
          </p>
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <button
              onClick={handleCancelReindex}
              style={{
                flex: 1,
                padding: '0.5rem',
                backgroundColor: '#6c757d',
                color: 'white',
                border: 'none',
                borderRadius: '6px',
                cursor: 'pointer',
                fontWeight: 500
              }}
            >
              Cancel
            </button>
            <button
              onClick={handleConfirmReindex}
              style={{
                flex: 1,
                padding: '0.5rem',
                backgroundColor: '#dc3545',
                color: 'white',
                border: 'none',
                borderRadius: '6px',
                cursor: 'pointer',
                fontWeight: 500
              }}
            >
              Confirm
            </button>
          </div>
        </div>
      )}

      {error && (
        <div style={{ marginTop: '1rem' }}>
          <ErrorMessage message={error} />
        </div>
      )}

      {result && (
        <div style={{ marginTop: '1rem' }}>
          <div style={{
            padding: '1rem',
            backgroundColor: 'rgba(40, 167, 69, 0.1)',
            border: '1px solid rgba(40, 167, 69, 0.3)',
            borderRadius: '8px',
            marginBottom: '1rem'
          }}>
            <p style={{ margin: 0, fontWeight: 600, marginBottom: '0.5rem', color: '#28a745' }}>
              ✓ Reindexing Complete
            </p>
          </div>

          <table style={{
            width: '100%',
            borderCollapse: 'collapse',
            fontSize: '0.9rem',
            marginBottom: '1rem'
          }}>
            <thead>
              <tr style={{ borderBottom: '2px solid var(--border-color, #dee2e6)' }}>
                <th style={{ padding: '0.5rem', textAlign: 'left', fontWeight: 600 }}>Metric</th>
                <th style={{ padding: '0.5rem', textAlign: 'right', fontWeight: 600 }}>Value</th>
              </tr>
            </thead>
            <tbody>
              <tr style={{ borderBottom: '1px solid var(--border-color, #e9ecef)' }}>
                <td style={{ padding: '0.5rem' }}>Total Documents</td>
                <td style={{ padding: '0.5rem', textAlign: 'right', fontWeight: 600 }}>
                  {result.total_documents}
                </td>
              </tr>
              <tr style={{ borderBottom: '1px solid var(--border-color, #e9ecef)' }}>
                <td style={{ padding: '0.5rem' }}>Successful</td>
                <td style={{ padding: '0.5rem', textAlign: 'right', fontWeight: 600, color: '#28a745' }}>
                  {result.successful_documents}
                </td>
              </tr>
              <tr style={{ borderBottom: '1px solid var(--border-color, #e9ecef)' }}>
                <td style={{ padding: '0.5rem' }}>Failed</td>
                <td style={{ padding: '0.5rem', textAlign: 'right', fontWeight: 600, color: '#dc3545' }}>
                  {result.failed_documents}
                </td>
              </tr>
              <tr>
                <td style={{ padding: '0.5rem' }}>Total Units Indexed</td>
                <td style={{ padding: '0.5rem', textAlign: 'right', fontWeight: 600 }}>
                  {result.total_units_indexed}
                </td>
              </tr>
            </tbody>
          </table>

          {hasErrors && (
            <div>
              <button
                onClick={() => setExpandErrors(!expandErrors)}
                style={{
                  width: '100%',
                  padding: '0.75rem',
                  backgroundColor: 'rgba(220, 53, 69, 0.1)',
                  border: '1px solid rgba(220, 53, 69, 0.3)',
                  borderRadius: '8px',
                  color: '#dc3545',
                  cursor: 'pointer',
                  fontWeight: 600,
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center'
                }}
              >
                <span>Error Details ({Object.keys(result.errors).length} documents)</span>
                <span>{expandErrors ? '▼' : '▶'}</span>
              </button>

              {expandErrors && (
                <div style={{
                  marginTop: '0.5rem',
                  padding: '1rem',
                  backgroundColor: 'rgba(220, 53, 69, 0.05)',
                  border: '1px solid rgba(220, 53, 69, 0.2)',
                  borderRadius: '8px',
                  maxHeight: '300px',
                  overflowY: 'auto'
                }}>
                  {Object.entries(result.errors).map(([docId, errors]) => (
                    <div key={docId} style={{ marginBottom: '1rem' }}>
                      <p style={{
                        margin: 0,
                        fontWeight: 600,
                        fontSize: '0.85rem',
                        fontFamily: 'monospace',
                        marginBottom: '0.25rem'
                      }}>
                        Document: {docId}
                      </p>
                      <ul style={{ margin: 0, paddingLeft: '1.5rem', fontSize: '0.85rem' }}>
                        {(errors as string[]).map((error, idx) => (
                          <li key={idx} style={{ color: '#dc3545' }}>{error}</li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default ReindexingTrigger;
