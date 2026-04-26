import React, { useEffect, useRef, useState } from 'react';
import type { QueryResponse } from '../types/query';
import CitationDetail from './CitationDetail';
import LoadingSpinner from './LoadingSpinner';
import ErrorMessage from './ErrorMessage';
import { parseCitationText } from '../utils/citationParser';

interface AnswerDisplayProps {
  queryResponse: QueryResponse | null;
  isLoading: boolean;
  error: string | null;
}

const AnswerDisplay: React.FC<AnswerDisplayProps> = ({ queryResponse, isLoading, error }) => {
  const [highlightedCitation, setHighlightedCitation] = useState<string | null>(null);
  const highlightTimeoutRef = useRef<number | null>(null);

  useEffect(() => {
    return () => {
      if (highlightTimeoutRef.current) {
        window.clearTimeout(highlightTimeoutRef.current);
      }
    };
  }, []);

  const handleCitationClick = (paragraphId: string) => {
    const element = document.getElementById(paragraphId);
    if (element) {
      element.scrollIntoView({ behavior: 'smooth', block: 'center' });

      setHighlightedCitation(paragraphId);

      if (highlightTimeoutRef.current) {
        window.clearTimeout(highlightTimeoutRef.current);
      }

      highlightTimeoutRef.current = window.setTimeout(() => {
        setHighlightedCitation(null);
      }, 2000);
    }
  };

  if (isLoading) {
    return (
      <div style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '3rem',
        color: '#495057'
      }}>
        <LoadingSpinner size="lg" />
        <p style={{ marginTop: '1rem', fontSize: '1.1rem' }}>Searching regulations...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="glass-panel" style={{
        padding: '2rem',
        borderRadius: '12px',
        marginTop: '2rem'
      }}>
        <ErrorMessage message={error} />
      </div>
    );
  }

  if (!queryResponse) {
    return (
      <div className="glass-panel" style={{
        padding: '3rem',
        textAlign: 'center',
        color: '#868e96',
        borderRadius: '12px',
        marginTop: '2rem'
      }}>
        <h3>No results yet</h3>
        <p>Ask a question to search through Norwegian educational regulations.</p>
      </div>
    );
  }

  const { rag_answer, citations, total_results, query_language_detected } = queryResponse;

  // Debug logging to console
  console.log('[AnswerDisplay] QueryResponse:', {
    hasRagAnswer: !!rag_answer,
    ragAnswer: rag_answer,
    citationsCount: citations.length,
    totalResults: total_results
  });

  return (
    <div className="answer-display" style={{ marginTop: '2rem' }}>
      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: '1rem',
        fontSize: '0.9rem',
        color: '#868e96'
      }}>
        <span>Found {total_results || citations.length} results</span>
        <span>Language: {query_language_detected || 'Detected'}</span>
      </div>

      {/* Show message when citations exist but no answer was generated */}
      {!rag_answer && citations.length > 0 && (
        <div className="glass-panel" style={{
          padding: '1.5rem',
          borderRadius: '12px',
          marginBottom: '2rem',
          backgroundColor: '#fff3cd',
          border: '1px solid #ffc107',
          boxShadow: '0 2px 8px rgba(0,0,0,0.05)'
        }}>
          <h3 style={{ marginTop: 0, color: '#856404', fontSize: '1rem' }}>
            ⚠️ Answer Generation Issue
          </h3>
          <p style={{ margin: '0.5rem 0 0 0', color: '#856404', fontSize: '0.95rem' }}>
            Citations were found, but the AI answer could not be generated. This may happen if:
          </p>
          <ul style={{ margin: '0.5rem 0 0 1.5rem', color: '#856404', fontSize: '0.9rem' }}>
            <li>The AI service is temporarily unavailable</li>
            <li>The generated answer did not meet citation validation requirements</li>
            <li>There was an error in the answer generation process</li>
          </ul>
          <p style={{ margin: '0.75rem 0 0 0', color: '#856404', fontSize: '0.9rem' }}>
            <strong>Next steps:</strong> Try rephrasing your question or check the browser console (F12) for more details.
          </p>
        </div>
      )}

      {rag_answer && (
        <div className="glass-panel" style={{
          padding: '2rem',
          borderRadius: '12px',
          marginBottom: '2rem',
          backgroundColor: '#fff',
          boxShadow: '0 4px 12px rgba(0,0,0,0.08)'
        }}>
          <h2 style={{ marginTop: 0, color: '#343a40' }}>Answer</h2>

          <div style={{ lineHeight: 1.7, fontSize: '1.05rem', color: '#212529' }}>
            {parseCitationText(
              rag_answer.answer,
              rag_answer.citations_used.map(c => c.paragraph_id)
            ).map((segment, index) => {
              if (segment.type === 'citation' && segment.paragraphId) {
                return (
                  <button
                    key={index}
                    onClick={() => segment.paragraphId && handleCitationClick(segment.paragraphId)}
                    style={{
                      background: 'transparent',
                      border: 'none',
                      color: 'var(--primary-color, #228be6)',
                      fontWeight: 600,
                      cursor: 'pointer',
                      padding: '0 2px',
                      fontSize: 'inherit',
                      textDecoration: 'underline'
                    }}
                    title="Jump to citation"
                  >
                    {segment.content}
                  </button>
                );
              }
              return <span key={index}>{segment.content}</span>;
            })}
          </div>

          <div style={{ marginTop: '1.5rem', display: 'flex', gap: '1rem', fontSize: '0.85rem' }}>
            {rag_answer.is_grounded !== undefined && (
              <span style={{
                padding: '4px 8px',
                borderRadius: '4px',
                backgroundColor: rag_answer.is_grounded ? '#d3f9d8' : (rag_answer.confidence_score === 0 ? '#f1f3f5' : '#ffe3e3'),
                color: rag_answer.is_grounded ? '#2b8a3e' : (rag_answer.confidence_score === 0 ? '#495057' : '#c92a2a')
              }}>
                {rag_answer.is_grounded ? 'Grounded in sources' : (rag_answer.confidence_score === 0 ? 'No information found' : 'Potential hallucination')}
              </span>
            )}
            {rag_answer.confidence_score !== undefined && (
              <span style={{
                padding: '4px 8px',
                borderRadius: '4px',
                backgroundColor: '#e7f5ff',
                color: '#1864ab'
              }}>
                Confidence: {Math.round(rag_answer.confidence_score * 100)}%
              </span>
            )}
          </div>
        </div>
      )}

      {citations.length > 0 && (
        <div className="citations-section">
          <h3 style={{ color: '#495057', marginBottom: '1rem' }}>
            Source Citations ({citations.length})
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {citations.map((citation) => (
              <div
                key={citation.paragraph_id}
                style={
                  highlightedCitation === citation.paragraph_id
                    ? {
                      boxShadow: '0 0 0 3px rgba(34, 139, 230, 0.5)',
                      borderRadius: '8px',
                      transition: 'box-shadow 0.3s ease'
                    }
                    : {}
                }
              >
                <CitationDetail citation={citation} />
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default AnswerDisplay;
