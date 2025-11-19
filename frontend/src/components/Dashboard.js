import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import api from '../services/api';
import './Dashboard.css';

const Dashboard = () => {
  const { user } = useAuth();
  const [stats, setStats] = useState({
    policies: 0,
    claims: 0,
    activePolicies: 0,
    pendingClaims: 0
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const [policiesRes, claimsRes] = await Promise.all([
        api.get('/api/policies'),
        api.get('/api/claims')
      ]);

      const policies = policiesRes.data.policies || [];
      const claims = claimsRes.data.claims || [];

      setStats({
        policies: policies.length,
        claims: claims.length,
        activePolicies: policies.filter(p => p.status === 'active').length,
        pendingClaims: claims.filter(c => c.status === 'pending').length
      });
    } catch (error) {
      console.error('Error fetching stats:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Loading dashboard...</div>;
  }

  return (
    <div className="dashboard-page">
      <h1>Dashboard</h1>
      <p className="welcome-message">Welcome, {user?.username}!</p>
      
      <div className="dashboard">
        <div className="stat-card">
          <h3>Total Policies</h3>
          <div className="value">{stats.policies}</div>
        </div>
        <div className="stat-card">
          <h3>Active Policies</h3>
          <div className="value">{stats.activePolicies}</div>
        </div>
        <div className="stat-card">
          <h3>Total Claims</h3>
          <div className="value">{stats.claims}</div>
        </div>
        <div className="stat-card">
          <h3>Pending Claims</h3>
          <div className="value">{stats.pendingClaims}</div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;

