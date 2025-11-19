import axios from 'axios';

// Use API Gateway if available, otherwise use services directly
const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:5000';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Service URLs for direct access
const SERVICES = {
  auth: 'http://localhost:5001',
  policy: 'http://localhost:5002',
  claim: 'http://localhost:5003'
};

// Helper to get service URLs directly if gateway is down
export const getServiceURL = (service) => {
  return SERVICES[service] || API_BASE;
};

// Helper to create API instance with fallback
const createServiceApi = (service, basePath = '') => {
  return axios.create({
    baseURL: SERVICES[service] + basePath,
    headers: {
      'Content-Type': 'application/json',
      'Authorization': api.defaults.headers.common['Authorization'] || ''
    }
  });
};

// Helper function to get service and path from URL
const getServiceFromUrl = (url) => {
  if (url.includes('/api/auth/')) {
    return { service: 'auth', path: url.replace('/api/auth', '') };
  } else if (url.includes('/api/policies')) {
    return { service: 'policy', path: url.replace('/api', '') };
  } else if (url.includes('/api/claims')) {
    return { service: 'claim', path: url.replace('/api', '') };
  }
  return null;
};

// Interceptor to handle gateway failures and fallback to direct services
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    
    // If gateway fails and we haven't retried, try direct service
    const shouldRetry = (
      error.code === 'ECONNREFUSED' || 
      error.code === 'ERR_NETWORK' || 
      error.code === 'ETIMEDOUT' ||
      !error.response ||
      (error.response?.status >= 500 && error.response?.status < 600)
    );
    
    if (shouldRetry && !originalRequest._retry) {
      const serviceInfo = getServiceFromUrl(originalRequest.url || '');
      
      if (serviceInfo) {
        originalRequest._retry = true;
        
        try {
          const serviceApi = axios.create({
            baseURL: SERVICES[serviceInfo.service],
            headers: {
              'Content-Type': 'application/json',
              'Authorization': api.defaults.headers.common['Authorization'] || ''
            }
          });
          
          // Use the same method and data
          const response = await serviceApi.request({
            method: originalRequest.method,
            url: serviceInfo.path,
            data: originalRequest.data,
            params: originalRequest.params
          });
          
          return response;
        } catch (fallbackError) {
          // If fallback also fails, return the original error
          return Promise.reject(fallbackError);
        }
      }
    }
    
    return Promise.reject(error);
  }
);

// Add token to requests if available
const token = localStorage.getItem('token');
if (token) {
  api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
}

export default api;

