import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import api from '../services/api';
import './Policies.css';

const Policies = () => {
  const { user } = useAuth();
  const [policies, setPolicies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchPolicies();
  }, []);

  const fetchPolicies = async () => {
    try {
      const response = await api.get('/api/policies');
      setPolicies(response.data.policies || []);
    } catch (error) {
      setError('Failed to fetch policies');
      console.error('Error fetching policies:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this policy?')) {
      return;
    }

    try {
      await api.delete(`/api/policies/${id}`);
      fetchPolicies();
    } catch (error) {
      alert('Failed to delete policy. Only admins can delete policies.');
    }
  };

  if (loading) {
    return <div className="loading">Loading policies...</div>;
  }

  return (
    <div className="policies-page">
      <div className="page-header">
        <h1>Insurance Policies</h1>
 <Link to="/policies/new" className="btn btn-primary">
          Create New Policy
        </Link>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {policies.length === 0 ? (
        <div className="empty-state">
          <p>No policies found. Create your first policy!</p>
        </div>
      ) : (
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Policy Number</th>
                <th>Type</th>
                <th>Coverage Amount</th>
                <th>Premium</th>
                <th>Start Date</th>
                <th>End Date</th>
                <th>Status</th>
                {user?.role === 'admin' && <th>User</th>}
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {policies.map((policy) => (
                <tr key={policy.id}>
                  <td>{policy.policy_number}</td>
                  <td>{policy.policy_type}</td>
                  <td>${parseFloat(policy.coverage_amount).toLocaleString()}</td>
                  <td>${parseFloat(policy.premium_amount).toLocaleString()}</td>
                  <td>{new Date(policy.start_date).toLocaleDateString()}</td>
                  <td>{new Date(policy.end_date).toLocaleDateString()}</td>
                  <td>
                    <span className={`status-badge status-${policy.status}`}>
                      {policy.status}
                    </span>
                  </td>
                  {user?.role === 'admin' && (
                    <td>{policy.username || policy.email || 'N/A'}</td>
                  )}
                  <td>
                    <div className="btn-group">
                      <Link
                        to={`/policies/edit/${policy.id}`}
                        className="btn btn-sm btn-secondary"
                      >
                        Edit
                      </Link>
                      {user?.role === 'admin' && (
                        <button
                          onClick={() => handleDelete(policy.id)}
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

export default Policies;

