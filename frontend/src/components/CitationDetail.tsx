import React, { useState } from 'react';
import type { Citation } from '../types/query';

interface CitationDetailProps {
  citation: Citation;
}

const CitationDetail: React.FC<CitationDetailProps> = ({ citation }) => {
  const [isExpanded, setIsExpanded] = useState(false);
  const maxLength = 200;
  const content = citation.content || '';
  const shouldTruncate = content.length > maxLength;
  
  const displayContent = isExpanded || !shouldTruncate 
    ? content 
    : `${content.slice(0, maxLength)}...`;

  const getSourceColor = (source: string) => {
    switch(source.toLowerCase()) {
      case 'lovdata': return '#e7f5ff'; // Light blue
      case 'nokut': return '#fff9db';   // Light yellow
      default: return '#f8f9fa';        // Light gray
    }
  };

  const getSourceTextColor = (source: string) => {
    switch(source.toLowerCase()) {
      case 'lovdata': return '#1971c2'; // Blue
      case 'nokut': return '#e67700';   // Orange
      default: return '#495057';        // Gray
    }
  };

  return (
    <div 
      id={citation.paragraph_id} 
      className="glass-panel citation-card"
      style={{
        padding: '1rem',
        marginBottom: '1rem',
        borderRadius: '8px',
        border: '1px solid rgba(0,0,0,0.05)',
        backgroundColor: 'rgba(255,255,255,0.7)',
        transition: 'all 0.3s ease'
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.5rem' }}>
        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          <span style={{ 
            fontSize: '0.8rem', 
            fontWeight: 'bold', 
            padding: '0.25rem 0.5rem', 
            borderRadius: '4px',
            backgroundColor: getSourceColor(citation.source),
            color: getSourceTextColor(citation.source),
            textTransform: 'uppercase'
          }}>
            {citation.source}
          </span>
          <h4 style={{ margin: 0, fontSize: '1.1rem' }}>{citation.section_reference}</h4>
        </div>
        {citation.relevance_score !== undefined && (
          <div style={{ fontSize: '0.8rem', color: '#868e96' }} title="Relevance Score">
            Match: {Math.round(citation.relevance_score * 100)}%
          </div>
        )}
      </div>

      <h5 style={{ margin: '0 0 0.5rem 0', fontWeight: 600, color: '#495057' }}>
        {citation.document_title}
      </h5>

      <div style={{ 
        lineHeight: 1.6, 
        fontSize: '0.95rem', 
        color: '#212529',
        whiteSpace: 'pre-wrap'
      }}>
        {displayContent}
      </div>

      {shouldTruncate && (
        <button 
          onClick={() => setIsExpanded(!isExpanded)}
          style={{
            background: 'none',
            border: 'none',
            color: 'var(--primary-color, #007bff)',
            padding: '0.5rem 0 0 0',
            cursor: 'pointer',
            fontSize: '0.9rem',
            fontWeight: 500
          }}
        >
          {isExpanded ? 'Show Less' : 'Read More'}
        </button>
      )}

      {citation.publication_date && (
        <div style={{ marginTop: '0.75rem', fontSize: '0.8rem', color: '#868e96' }}>
          Published: {new Date(citation.publication_date).toLocaleDateString()}
        </div>
      )}
    </div>
  );
};

export default CitationDetail;
