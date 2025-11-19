import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import api from '../services/api';
import './ClaimForm.css';

const ClaimForm = () => {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [policies, setPolicies] = useState([]);
  const [formData, setFormData] = useState({
    claim_number: '',
    policy_id: '',
    claim_type: '',
    claim_amount: '',
    claim_date: '',
    description: '',
    status: 'pending'
  });

  useEffect(() => {
    fetchPolicies();
    if (id) {
      fetchClaim();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const fetchPolicies = async () => {
    try {
      const response = await api.get('/api/policies');
      setPolicies(response.data.policies || []);
    } catch (error) {
      console.error('Error fetching policies:', error);
    }
  };

  const fetchClaim = async () => {
    try {
      const response = await api.get(`/api/claims/${id}`);
      const claim = response.data;
      setFormData({
        claim_number: claim.claim_number,
        policy_id: claim.policy_id,
        claim_type: claim.claim_type,
        claim_amount: claim.claim_amount,
        claim_date: claim.claim_date,
        description: claim.description || '',
        status: claim.status
      });
    } catch (error) {
      setError('Failed to fetch claim');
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
      const submitData = { ...formData };
      // Only admin can change status
      if (user?.role !== 'admin') {
        delete submitData.status;
      }

      if (id) {
        await api.put(`/api/claims/${id}`, submitData);
      } else {
        await api.post('/api/claims', submitData);
      }
      navigate('/claims');
    } catch (error) {
      setError(error.response?.data?.error || 'Failed to save claim');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="claim-form-page">
      <h1>{id ? 'Edit Claim' : 'Create New Claim'}</h1>
      
      {error && <div className="alert alert-error">{error}</div>}

      <div className="form-container">
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Claim Number *</label>
            <input
              type="text"
              name="claim_number"
              value={formData.claim_number}
              onChange={handleChange}
              required
              placeholder="CLM-001"
            />
          </div>

          <div className="form-group">
            <label>Policy *</label>
            <select
              name="policy_id"
              value={formData.policy_id}
              onChange={handleChange}
              required
            >
              <option value="">Select policy</option>
              {policies.map((policy) => (
                <option key={policy.id} value={policy.id}>
                  {policy.policy_number} - {policy.policy_type}
                </option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label>Claim Type *</label>
            <select
              name="claim_type"
              value={formData.claim_type}
              onChange={handleChange}
              required
            >
              <option value="">Select type</option>
              <option value="Medical">Medical</option>
              <option value="Accident">Accident</option>
              <option value="Theft">Theft</option>
              <option value="Damage">Damage</option>
              <option value="Other">Other</option>
            </select>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Claim Amount ($) *</label>
              <input
                type="number"
                name="claim_amount"
                value={formData.claim_amount}
                onChange={handleChange}
                required
                min="0"
                step="0.01"
                placeholder="5000"
              />
            </div>

            <div className="form-group">
              <label>Claim Date *</label>
              <input
                type="date"
                name="claim_date"
                value={formData.claim_date}
                onChange={handleChange}
                required
              />
            </div>
          </div>

          <div className="form-group">
            <label>Description</label>
            <textarea
              name="description"
              value={formData.description}
              onChange={handleChange}
              placeholder="Enter claim description..."
            />
          </div>

          {user?.role === 'admin' && (
            <div className="form-group">
              <label>Status</label>
              <select
                name="status"
                value={formData.status}
                onChange={handleChange}
              >
                <option value="pending">Pending</option>
                <option value="processing">Processing</option>
                <option value="approved">Approved</option>
                <option value="rejected">Rejected</option>
              </select>
            </div>
          )}

          <div className="form-actions">
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Saving...' : id ? 'Update Claim' : 'Create Claim'}
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => navigate('/claims')}
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default ClaimForm;

