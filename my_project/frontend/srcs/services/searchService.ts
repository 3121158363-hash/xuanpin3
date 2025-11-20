// frontend/src/services/searchService.ts
import apiClient from './api';
import { KeywordSearch, KeywordSearchDetail } from '../types';

const getSearchHistory = () => {
  return apiClient.get<KeywordSearch[]>('/searches/');
};

const getSearchDetail = (id: number) => {
  return apiClient.get<KeywordSearchDetail>(`/searches/${id}/`);
};

const createSearch = (keyword: string) => {
  return apiClient.post<KeywordSearchDetail>('/searches/create/', { keyword });
};

const searchService = {
  getSearchHistory,
  getSearchDetail,
  createSearch,
};

export default searchService;
