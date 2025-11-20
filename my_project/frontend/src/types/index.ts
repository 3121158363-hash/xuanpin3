// frontend/src/types/index.ts

// Based on CrippsScoreSerializer
export interface CrippsScore {
  c_score: number;
  r_score: number;
  i_score: number;
  p_score: number;
  s_score: number;
  final_score: number;
}

// Based on ProductOpportunitySerializer
export interface ProductOpportunity {
  id: number;
  product_name: string;
  product_url: string;
  notes: string | null;
  crippsscore: CrippsScore;
}

// Based on KeywordSearchSerializer
export interface KeywordSearch {
  id: number;
  keyword: string;
  created_at: string;
  updated_at: string;
}

// Based on KeywordSearchDetailSerializer
export interface KeywordSearchDetail extends KeywordSearch {
  products: ProductOpportunity[];
}

// Based on UserCostProfileSerializer
export interface UserCostProfile {
  cost_of_goods_sold: number;
  shipping_cost: number;
  amazon_referral_fee: number;
  ad_spend_percentage: number;
}

// Based on UserProfileSerializer
export interface UserProfile {
  username: string;
  email: string;
  subscription_tier: 'free' | 'pro' | 'premium';
  subscription_tier_display: string;
  semrush_strategy: 'detailed' | 'broad';
  daily_api_search_limit: number;
  daily_api_searches_used: number;
  cost_profile: UserCostProfile;
}

// Based on UserLoginDetailSerializer
export interface User {
  id: number;
  username: string;
  email: string;
  is_superuser: boolean;
  is_staff: boolean;
  profile: UserProfile;
}

// For the auth response
export interface AuthResponse {
  key: string;
  token: string;
  user: User;
}
