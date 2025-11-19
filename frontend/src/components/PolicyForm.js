import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import api from '../services/api';
import './PolicyForm.css';

const PolicyForm = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [formData, setFormData] = useState({
    policy_number: '',
    policy_type: '',
    coverage_amount: '',
    premium_amount: '',
    start_date: '',
    end_date: '',
    status: 'active'
  });

  useEffect(() => {
    if (id) {
      fetchPolicy();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const fetchPolicy = async () => {
    try {
      const response = await api.get(`/api/policies/${id}`);
      const policy = response.data;
      setFormData({
        policy_number: policy.policy_number,
        policy_type: policy.policy_type,
        coverage_amount: policy.coverage_amount,
        premium_amount: policy.premium_amount,
        start_date: policy.start_date,
        end_date: policy.end_date,
        status: policy.status
      });
    } catch (error) {
      setError('Failed to fetch policy');
    }
  };

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      if (id) {
        await api.put(`/api/policies/${id}`, formData);
      } else {
        await api.post('/api/policies', formData);
      }
      navigate('/policies');
    } catch (error) {
      setError(error.response?.data?.error || 'Failed to save policy');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="policy-form-page">
      <h1>{id ? 'Edit Policy' : 'Create New Policy'}</h1>
      
      {error && <div className="alert alert-error">{error}</div>}

      <div className="form-container">
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Policy Number *</label>
            <input
              type="text"
              name="policy_number"
              value={formData.policy_number}
              onChange={handleChange}
              required
              placeholder="POL-001"
            />
          </div>

          <div className="form-group">
            <label>Policy Type *</label>
            <select
              name="policy_type"
              value={formData.policy_type}
              onChange={handleChange}
              required
            >
              <option value="">Select type</option>
              <option value="Health">Health</option>
              <option value="Life">Life</option>
              <option value="Auto">Auto</option>
              <option value="Home">Home</option>
              <option value="Travel">Travel</option>
            </select>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Coverage Amount ($) *</label>
              <input
                type="number"
                name="coverage_amount"
                value={formData.coverage_amount}
                onChange={handleChange}
                required
                min="0"
                step="0.01"
                placeholder="100000"
              />
            </div>

            <div className="form-group">
              <label>Premium Amount ($) *</label>
              <input
                type="number"
                name="premium_amount"
                value={formData.premium_amount}
                onChange={handleChange}
                required
                min="0"
                step="0.01"
                placeholder="1000"
              />
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Start Date *</label>
              <input
                type="date"
                name="start_date"
                value={formData.start_date}
                onChange={handleChange}
                required
              />
            </div>

            <div className="form-group">
              <label>End Date *</label>
              <input
                type="date"
                name="end_date"
                value={formData.end_date}
                onChange={handleChange}
                required
              />
            </div>
          </div>

          <div className="form-group">
            <label>Status</label>
            <select
              name="status"
              value={formData.status}
              onChange={handleChange}
            >
              <option value="active">Active</option>
              <option value="inactive">Inactive</option>
              <option value="expired">Expired</option>
            </select>
          </div>

          <div className="form-actions">
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Saving...' : id ? 'Update Policy' : 'Create Policy'}
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => navigate('/policies')}
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default PolicyForm;

