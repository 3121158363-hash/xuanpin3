// frontend/src/services/authService.ts
import apiClient from './api';
import { AuthResponse } from '../types';
import { AxiosResponse } from 'axios';

const register = (data: any) => {
  return apiClient.post('/auth/registration/', data);
};

const login = (data: any): Promise<AxiosResponse<AuthResponse>> => {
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
