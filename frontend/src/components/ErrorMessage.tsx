import React from 'react';

interface ErrorMessageProps {
  message: string;
  onRetry?: () => void;
}

const ErrorMessage: React.FC<ErrorMessageProps> = ({ message, onRetry }) => {
  return (
    <div className="glass-panel error-message" style={{ 
      padding: '1rem', 
      borderLeft: '4px solid #dc3545',
      backgroundColor: 'rgba(220, 53, 69, 0.1)',
      display: 'flex',
      alignItems: 'center',
      gap: '1rem',
      marginBottom: '1rem'
    }}>
      <span style={{ fontSize: '1.5rem' }}>⚠️</span>
      <div style={{ flex: 1 }}>
        <p style={{ margin: 0, fontWeight: 500 }}>Error</p>
        <p style={{ margin: 0 }}>{message}</p>
      </div>
      {onRetry && (
        <button 
          onClick={onRetry}
          style={{
            padding: '0.5rem 1rem',
            background: 'transparent',
            border: '1px solid #dc3545',
            color: '#dc3545',
            borderRadius: '4px',
            cursor: 'pointer'
          }}
        >
          Retry
        </button>
      )}
    </div>
  );
};

export default ErrorMessage;
