import axios from 'axios';

const api = axios.create({ baseURL: 'http://localhost:8000/api', timeout: 30000 });

api.interceptors.response.use(
  r => r,
  err => {
    const msg = err.response?.data?.error || err.response?.data?.details || err.message || 'Unexpected error';
    return Promise.reject(new Error(typeof msg === 'object' ? JSON.stringify(msg) : msg));
  }
);

export const predictClaim  = data     => api.post('/predict/', data);
export const predictText   = text     => api.post('/predict-text/', { text });
export const fetchBias     = ()       => api.get('/bias/');
export const uploadFile    = formData => api.post('/upload/', formData, { headers: { 'Content-Type': 'multipart/form-data' } });
