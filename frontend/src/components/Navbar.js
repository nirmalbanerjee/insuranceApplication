import React from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import './Navbar.css';

const Navbar = () => {
  const { isAuthenticated, user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  if (!isAuthenticated) {
    return null;
  }

  return (
    <nav className="navbar">
      <h1>Insurance App</h1>
      <div className="navbar-nav">
        <Link to="/dashboard" className={location.pathname === '/dashboard' ? 'active' : ''}>
          Dashboard
        </Link>
        <Link to="/policies" className={location.pathname.startsWith('/policies') ? 'active' : ''}>
          Policies
        </Link>
        <Link to="/claims" className={location.pathname.startsWith('/claims') ? 'active' : ''}>
          Claims
        </Link>
        <div className="user-info">
          <span className="user-badge">{user?.role || 'user'}</span>
          <span>{user?.username || 'User'}</span>
          <button className="logout-btn" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;

