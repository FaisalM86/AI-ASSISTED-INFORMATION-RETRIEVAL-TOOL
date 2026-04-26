import React, { useState, type KeyboardEvent } from 'react';
import LoadingSpinner from './LoadingSpinner';
import ErrorMessage from './ErrorMessage';

interface QueryInputProps {
  onSubmit: (query: string, language: 'en' | 'no') => void;
  isLoading: boolean;
  error: string | null;
}

const QueryInput: React.FC<QueryInputProps> = ({ onSubmit, isLoading, error }) => {
  const [query, setQuery] = useState('');
  const [language, setLanguage] = useState<'en' | 'no'>('en');
  const maxChars = 1000;

  const handleSubmit = () => {
    if (!query.trim() || isLoading) return;
    onSubmit(query, language);
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      handleSubmit();
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setQuery(e.target.value);
  };

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', borderRadius: '12px', background: 'rgba(255,255,255,0.8)', boxShadow: '0 4px 6px rgba(0,0,0,0.05)' }}>
      <div style={{ marginBottom: '1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
        <h3 style={{ margin: 0 }}>Ask a Question</h3>
        
        <div className="language-toggle" style={{ display: 'flex', background: '#f1f3f5', borderRadius: '6px', padding: '4px' }}>
          <button
            onClick={() => setLanguage('en')}
            style={{
              border: 'none',
              background: language === 'en' ? 'white' : 'transparent',
              padding: '6px 12px',
              borderRadius: '4px',
              boxShadow: language === 'en' ? '0 1px 3px rgba(0,0,0,0.1)' : 'none',
              cursor: 'pointer',
              fontWeight: language === 'en' ? 600 : 400,
              color: language === 'en' ? '#228be6' : '#495057'
            }}
          >
            English
          </button>
          <button
            onClick={() => setLanguage('no')}
            style={{
              border: 'none',
              background: language === 'no' ? 'white' : 'transparent',
              padding: '6px 12px',
              borderRadius: '4px',
              boxShadow: language === 'no' ? '0 1px 3px rgba(0,0,0,0.1)' : 'none',
              cursor: 'pointer',
              fontWeight: language === 'no' ? 600 : 400,
              color: language === 'no' ? '#228be6' : '#495057'
            }}
          >
            Norwegian
          </button>
        </div>
      </div>

      <div style={{ position: 'relative' }}>
        <textarea
          value={query}
          onChange={handleChange}
          onKeyDown={handleKeyDown}
          placeholder={language === 'en' ? "Ask about educational regulations..." : "Spør om utdanningsforskrifter..."}
          disabled={isLoading}
          maxLength={maxChars}
          style={{
            width: '100%',
            height: '120px',
            padding: '1rem',
            borderRadius: '8px',
            border: error ? '1px solid #dc3545' : '1px solid #ced4da',
            resize: 'vertical',
            fontSize: '1rem',
            fontFamily: 'inherit',
            outline: 'none',
            boxSizing: 'border-box'
          }}
        />
        <div style={{ 
          position: 'absolute', 
          bottom: '10px', 
          right: '10px', 
          fontSize: '0.75rem', 
          color: query.length > maxChars * 0.9 ? '#dc3545' : '#adb5bd' 
        }}>
          {query.length}/{maxChars}
        </div>
      </div>

      {error && (
        <div style={{ marginTop: '0.5rem', marginBottom: '0.5rem' }}>
          <ErrorMessage message={error} />
        </div>
      )}

      <div style={{ marginTop: '1rem', display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: '1rem' }}>
        <span style={{ fontSize: '0.85rem', color: '#868e96' }} className="keyboard-hint">
          Press <kbd style={{ background: '#f8f9fa', border: '1px solid #dee2e6', borderRadius: '3px', padding: '0 4px' }}>Ctrl</kbd> + <kbd style={{ background: '#f8f9fa', border: '1px solid #dee2e6', borderRadius: '3px', padding: '0 4px' }}>Enter</kbd> to submit
        </span>
        <button
          onClick={handleSubmit}
          disabled={isLoading || !query.trim()}
          style={{
            padding: '0.75rem 2rem',
            background: 'var(--primary-color, #228be6)',
            color: 'white',
            border: 'none',
            borderRadius: '6px',
            fontSize: '1rem',
            fontWeight: 600,
            cursor: isLoading || !query.trim() ? 'not-allowed' : 'pointer',
            opacity: isLoading || !query.trim() ? 0.7 : 1,
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}
        >
          {isLoading ? (
            <>
              <LoadingSpinner size="sm" />
              Processing...
            </>
          ) : (
            'Ask AI'
          )}
        </button>
      </div>
    </div>
  );
};

export default QueryInput;
