import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Attach Authorization Token and X-Session-ID automatically
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('agri_jwt_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  let sessionId = localStorage.getItem('agri_session_id');
  if (!sessionId) {
    sessionId = 'session_' + Math.random().toString(36).substring(2, 12);
    localStorage.setItem('agri_session_id', sessionId);
  }
  config.headers['X-Session-ID'] = sessionId;

  return config;
});

export default apiClient;
