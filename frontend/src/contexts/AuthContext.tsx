import React, { createContext, useContext, useState, useEffect, type ReactNode } from 'react';
import { authService } from '../services/api';
import type { User } from '../types/user';

interface AuthContextType {
  user: User | null;
  login: (token: string, user: User) => void;
  logout: () => void;
  isAuthenticated: boolean;
  loading: boolean;
  isAdmin: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

// Decode JWT token without external library
const decodeToken = (token: string): { exp: number } | null => {
  try {
    const base64Url = token.split('.')[1];
    let base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
    // Add base64 padding if needed
    while (base64.length % 4 !== 0) {
      base64 += '=';
    }
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split('')
        .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
        .join('')
    );
    return JSON.parse(jsonPayload);
  } catch (error) {
    console.error('Failed to decode token:', error);
    return null;
  }
};

export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [tokenExpirationTimer, setTokenExpirationTimer] = useState<number | null>(null);

  // Setup token expiration monitoring
  const setupTokenExpiration = (token: string) => {
    // Clear existing timer
    if (tokenExpirationTimer) {
      clearTimeout(tokenExpirationTimer);
    }

    const decoded = decodeToken(token);
    if (!decoded || !decoded.exp) {
      return;
    }

    const expirationTime = decoded.exp * 1000; // Convert to milliseconds
    const currentTime = Date.now();
    const timeUntilExpiration = expirationTime - currentTime;

    // Warn 5 minutes before expiration
    const warningTime = timeUntilExpiration - 5 * 60 * 1000;
    
    if (warningTime > 0) {
      setTimeout(() => {
        console.warn('Session will expire in 5 minutes. Please save your work.');
        // You could show a notification to the user here
      }, warningTime);
    }

    // Auto-logout at expiration
    if (timeUntilExpiration > 0) {
      const expirationTimer = window.setTimeout(() => {
        console.warn('Session expired. Logging out...');
        logout();
        window.location.href = '/login';
      }, timeUntilExpiration);
      
      // Store the expiration timer to clear it if needed
      setTokenExpirationTimer(expirationTimer);
    }
  };

  // Initialize auth state on app load
  useEffect(() => {
    const initializeAuth = async () => {
      const token = localStorage.getItem('token');
      
      if (!token) {
        setLoading(false);
        return;
      }

      try {
        // Validate token by fetching current user
        const userData = await authService.getCurrentUser();
        setUser(userData);
        
        // Setup token expiration monitoring
        setupTokenExpiration(token);
      } catch (error) {
        // Token is invalid or expired, clear it
        console.error('Failed to restore session:', error);
        localStorage.removeItem('token');
        setUser(null);
      } finally {
        setLoading(false);
      }
    };

    initializeAuth();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Cleanup timer on unmount
  useEffect(() => {
    return () => {
      if (tokenExpirationTimer) {
        clearTimeout(tokenExpirationTimer);
      }
    };
  }, [tokenExpirationTimer]);

  const login = (token: string, userData: User) => {
    localStorage.setItem('token', token);
    setUser(userData);
    
    // Setup token expiration monitoring for new login
    setupTokenExpiration(token);
  };

  const logout = () => {
    // Clear expiration timer
    if (tokenExpirationTimer) {
      clearTimeout(tokenExpirationTimer);
      setTokenExpirationTimer(null);
    }
    
    localStorage.removeItem('token');
    setUser(null);
  };

  const isAdmin = user?.role === 'admin';

  return (
    <AuthContext.Provider value={{
      user,
      login,
      logout,
      isAuthenticated: !!user,
      loading,
      isAdmin
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
