// frontend/src/services/api.ts
import axios from 'axios';

// Get the backend API URL from environment variables.
// The Vite build tool replaces `import.meta.env.VITE_API_BASE_URL` with the actual value at build time.
// Fallback to a default for local development if the env var is not set.
const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';

const apiClient = axios.create({
  baseURL: baseURL,
  headers: {
    'Content-Type': 'application/json',
  },
});

apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      // In dj-rest-auth, the token should be prefixed with "Token ".
      // However, if you are using Simple JWT, it should be "Bearer ".
      // Let's stick to the setup for dj-rest-auth.
      config.headers['Authorization'] = `Token ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

export default apiClient;
