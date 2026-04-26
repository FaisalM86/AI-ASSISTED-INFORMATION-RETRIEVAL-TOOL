import React from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';

const Navbar: React.FC = () => {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  const isActive = (path: string) => location.pathname === path;

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <nav 
      className="glass-panel"
      style={{
        padding: '1rem 2rem',
        margin: '1rem',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        position: 'sticky',
        top: '1rem',
        zIndex: 100
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '2rem' }}>
        <Link 
          to="/" 
          style={{ 
            fontSize: '1.25rem', 
            fontWeight: 700,
            background: 'linear-gradient(135deg, var(--primary-color), #8b5cf6)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent'
          }}
        >
          AI Regulation Asst.
        </Link>
        
        <div style={{ display: 'flex', gap: '1rem' }}>
          <Link 
            to="/" 
            style={{ 
              color: isActive('/') ? 'var(--primary-color)' : 'var(--text-secondary)',
              fontWeight: isActive('/') ? 600 : 500
            }}
          >
            Chat
          </Link>
          {user?.role === 'admin' && (
            <Link 
              to="/admin"
              style={{ 
                color: isActive('/admin') ? 'var(--primary-color)' : 'var(--text-secondary)',
                fontWeight: isActive('/admin') ? 600 : 500
              }}
            >
              Admin
            </Link>
          )}
        </div>
      </div>

      <div>
        {user ? (
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
              {user.username}
            </span>
            <button 
              onClick={handleLogout}
              style={{
                padding: '0.5rem 1rem',
                backgroundColor: 'transparent',
                border: '1px solid var(--border-color)',
                color: 'var(--text-primary)',
                fontSize: '0.875rem'
              }}
            >
              Logout
            </button>
          </div>
        ) : (
          <Link to="/login">
            <button style={{ padding: '0.5rem 1.5rem', fontSize: '0.875rem' }}>
              Login
            </button>
          </Link>
        )}
      </div>
    </nav>
  );
};

export default Navbar;
