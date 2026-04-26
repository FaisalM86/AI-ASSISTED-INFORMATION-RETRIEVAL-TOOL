import axios, { AxiosError } from 'axios';
import type { LoginRequest, LoginResponse } from '../types/user';
import type { QueryRequest, QueryResponse } from '../types/query';
import type { IndexingResult, IndexingStatus, ReindexingResult, DocumentListResponse } from '../types/document';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    // Handle 401 Unauthorized - token expired or invalid
    if (error.response?.status === 401) {
      // Don't redirect if this is a login request failure
      const isLoginRequest = error.config?.url?.includes('/api/auth/login');

      if (!isLoginRequest) {
        // Clear invalid token
        localStorage.removeItem('token');

        // Store current path for redirect after login
        const currentPath = window.location.pathname;
        if (currentPath !== '/login') {
          localStorage.setItem('redirectAfterLogin', currentPath);
        }

        // Redirect to login
        window.location.href = '/login';
      }
    }

    return Promise.reject(error);
  }
);

export const authService = {
  login: async (credentials: LoginRequest): Promise<LoginResponse> => {
    // Convert to URL-encoded form data to match OAuth2PasswordRequestForm
    const formData = new URLSearchParams();
    formData.append('username', credentials.username);
    formData.append('password', credentials.password);

    const response = await api.post<LoginResponse>('/api/auth/login', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
    return response.data;
  },
  getCurrentUser: async () => {
    const response = await api.get('/api/auth/me');
    return response.data;
  },
};

export const queryService = {
  submitQuery: async (request: QueryRequest): Promise<QueryResponse> => {
    try {
      console.log('[API] Submitting query:', request);
      
      const response = await api.post<QueryResponse>('/api/query/ask', request);
      
      console.log('[API] Query response:', response.data);
      return response.data;
    } catch (error) {
      if (axios.isAxiosError(error)) {
        const axiosError = error as AxiosError<{ detail: string }>;
        
        // Network error
        if (!axiosError.response) {
          throw new Error('Network error: Unable to reach the server. Please check your connection.');
        }
        
        // API validation error
        if (axiosError.response.status === 400) {
          const detail = axiosError.response.data?.detail || 'Invalid request';
          throw new Error(`Validation error: ${detail}`);
        }
        
        // Authentication error
        if (axiosError.response.status === 401) {
          throw new Error('Authentication required. Please log in.');
        }
        
        // Server error
        if (axiosError.response.status >= 500) {
          throw new Error('Server error. Please try again later.');
        }
        
        // Other errors
        throw new Error(axiosError.response.data?.detail || 'An unexpected error occurred');
      }
      
      // Unknown error
      throw new Error('An unexpected error occurred');
    }
  },
  
  submitQueryWithAnswer: async (query: string, language: 'en' | 'no' = 'en', topK: number = 5): Promise<QueryResponse> => {
    return queryService.submitQuery({
      query,
      language,
      top_k: topK,
      use_hybrid: true,
      generate_answer: true
    });
  }
};

export const adminService = {
  uploadDocument: async (
    file: File,
    source: string,
    title: string,
    publicationDate?: string,
    metadata?: object
  ) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('source', source);
    formData.append('title', title);
    if (publicationDate) {
      formData.append('publication_date', publicationDate);
    }
    if (metadata) {
      formData.append('metadata', JSON.stringify(metadata));
    }

    const response = await api.post('/api/admin/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  getDocuments: async (page: number = 1, size: number = 20, source?: string, status?: string): Promise<DocumentListResponse> => {
    const params = new URLSearchParams();
    params.append('page', String(page));
    params.append('size', String(size));
    if (source) params.append('source', source);
    if (status) params.append('status_filter', status);

    const response = await api.get(`/api/admin/documents?${params.toString()}`);
    return response.data;
  },

  preprocessDocument: async (documentId: string) => {
    const response = await api.post(`/api/admin/documents/${documentId}/preprocess`);
    return response.data;
  },

  indexDocument: async (documentId: string): Promise<IndexingResult> => {
    const response = await api.post(`/api/admin/documents/${documentId}/index`);
    return response.data;
  },

  getIndexingStatus: async (documentId: string): Promise<IndexingStatus> => {
    const response = await api.get(`/api/admin/documents/${documentId}/indexing-status`);
    return response.data;
  },

  reindexDocuments: async (source?: string, force: boolean = false): Promise<ReindexingResult> => {
    const params = new URLSearchParams();
    if (source) params.append('source', source);
    params.append('force', String(force));

    const response = await api.post(`/api/admin/reindex?${params.toString()}`);
    return response.data;
  },

  deleteDocument: async (documentId: string) => {
    const response = await api.delete(`/api/admin/documents/${documentId}`);
    return response.data;
  },
};

export default api;
