// frontend/src/services/authService.ts
import apiClient from './api';

const register = (data: any) => {
  // Use the central apiClient which has the correct baseURL
  return apiClient.post('/auth/registration/', data);
};

const login = (data: any) => {
  // Use the central apiClient
  return apiClient.post('/auth/login/', data);
};

const logout = () => {
  // The token is stored under the key 'token', not 'user'.
  // We should also inform the backend if possible via an API call.
  // For now, let's just remove the token from localStorage.
  localStorage.removeItem('token');
};

const authService = {
  register,
  login,
  logout,
};

export default authService;
