import React, { useState } from 'react';
import QueryInput from '../components/QueryInput';
import AnswerDisplay from '../components/AnswerDisplay';
import { queryService } from '../services/api';
import type { QueryResponse } from '../types/query';
import './HomePage.css';

const HomePage: React.FC = () => {
  const [queryResponse, setQueryResponse] = useState<QueryResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleQuerySubmit = async (query: string, language: 'en' | 'no') => {
    setIsLoading(true);
    setError(null);
    setQueryResponse(null);

    try {
      const response = await queryService.submitQueryWithAnswer(query, language);
      setQueryResponse(response);
    } catch (err: any) {
      console.error('Query error:', err);
      setError(err.message || 'An unexpected error occurred. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="landing-page">
      <div className="aurora-background" />

      <div className="content-wrapper">
        <div className="hero-section">
          <div className="badge">AI-Powered Regulatory Search</div>
          <h1 className="hero-title">
            Norwegian Educational <br /> Regulations AI
          </h1>
          <p className="hero-subtitle">
            Instantly search and interpret Lovdata and NOKUT regulations with advanced AI assistance.
          </p>
        </div>

        <div className="search-container">
          <QueryInput
            onSubmit={handleQuerySubmit}
            isLoading={isLoading}
            error={error}
          />
        </div>

        <div className="results-container">
          <AnswerDisplay
            queryResponse={queryResponse}
            isLoading={isLoading}
            error={error}
          />
        </div>
      </div>
    </div>
  );
};

export default HomePage;
