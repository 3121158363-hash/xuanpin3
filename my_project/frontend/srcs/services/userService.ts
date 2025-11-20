// frontend/src/services/userService.ts
import apiClient from './api';
import { UserProfile, UserCostProfile } from '../types';

const getProfile = () => {
  return apiClient.get<UserProfile>('/profile/');
};

const updateProfile = (data: Partial<UserProfile>) => {
  return apiClient.put<UserProfile>('/profile/', data);
};

const getCostProfile = () => {
  return apiClient.get<UserCostProfile>('/profile/costs/');
};

const updateCostProfile = (data: Partial<UserCostProfile>) => {
  return apiClient.put<UserCostProfile>('/profile/costs/', data);
};

const userService = {
  getProfile,
  updateProfile,
  getCostProfile,
  updateCostProfile,
};

export default userService;
