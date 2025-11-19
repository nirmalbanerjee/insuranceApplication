import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import api from '../services/api';
import './Claims.css';

const Claims = () => {
  const { user } = useAuth();
  const [claims, setClaims] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const claimsRes = await api.get('/api/claims');
      setClaims(claimsRes.data.claims || []);
    } catch (error) {
      setError('Failed to fetch claims');
      console.error('Error fetching claims:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this claim?')) {
      return;
    }

    try {
      await api.delete(`/api/claims/${id}`);
      fetchData();
    } catch (error) {
      alert('Failed to delete claim. Only admins can delete claims.');
    }
  };

  if (loading) {
    return <div className="loading">Loading claims...</div>;
  }

  return (
    <div className="claims-page">
      <div className="page-header">
        <h1>Insurance Claims</h1>
        <Link to="/claims/new" className="btn btn-primary">
          Create New Claim
        </Link>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {claims.length === 0 ? (
        <div className="empty-state">
          <p>No claims found. Create your first claim!</p>
        </div>
      ) : (
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Claim Number</th>
                <th>Policy Number</th>
                <th>Type</th>
                <th>Amount</th>
                <th>Claim Date</th>
                <th>Status</th>
                {user?.role === 'admin' && <th>User</th>}
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {claims.map((claim) => (
                <tr key={claim.id}>
                  <td>{claim.claim_number}</td>
                  <td>{claim.policy_number || 'N/A'}</td>
                  <td>{claim.claim_type}</td>
                  <td>${parseFloat(claim.claim_amount).toLocaleString()}</td>
                  <td>{new Date(claim.claim_date).toLocaleDateString()}</td>
                  <td>
                    <span className={`status-badge status-${claim.status}`}>
                      {claim.status}
                    </span>
                  </td>
                  {user?.role === 'admin' && (
                    <td>{claim.username || claim.email || 'N/A'}</td>
                  )}
                  <td>
                    <div className="btn-group">
                      <Link
                        to={`/claims/edit/${claim.id}`}
                        className="btn btn-sm btn-secondary"
                      >
                        Edit
                      </Link>
                      {user?.role === 'admin' && (
                        <button
                          onClick={() => handleDelete(claim.id)}
                          className="btn btn-sm btn-danger"
                        >
                          Delete
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default Claims;

