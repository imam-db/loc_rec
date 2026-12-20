// Location types
export interface Location {
  id: string
  lat: number
  lon: number
  address?: string
  name?: string
}

export interface LocationScore {
  score: number
  h3_id: string
  factors: ScoreFactor[]
  recommendation: string
  confidence: number
}

export interface ScoreFactor {
  name: string
  value: string
  score: number
  description: string
  impact: 'positive' | 'negative' | 'neutral'
}

// Heatmap types
export interface HeatmapData {
  h3_id: string
  score: number
  lat: number
  lon: number
  category: string
  area_name?: string
  pop_density?: number
  competitor_count?: number
  confidence?: number
}

export interface HeatmapResponse {
  city: string
  category: string
  hex_scores: HeatmapData[]
  top_areas: TopArea[]
  metadata: HeatmapMetadata
}

export interface TopArea {
  rank: number
  h3_id: string
  score: number
  confidence: number
  area_name: string
  description: string
  pop_density?: number
  income_proxy?: number
  competitor_count?: number
  lat: number
  lon: number
}

export interface HeatmapMetadata {
  total_hexes: number
  avg_score: number
  max_score: number
  min_score: number
  generated_at: string
}

// Comparison types
export interface LocationComparison {
  location: Location
  score: number
  h3_id: string
  factors: ScoreFactor[]
  pros: string[]
  cons: string[]
  recommendation: string
  confidence: number
}

export interface ComparisonResponse {
  category: string
  locations: LocationComparison[]
  best_location: Location
  summary: string
  generated_at: string
}

export interface LocationInput {
  lat: number
  lon: number
  name?: string
}

// Multi-branch types
export interface MultiBranchRequest {
  branch_count: number
  category: string
  city: string
  min_distance_km?: number
  min_score_threshold?: number
}

export interface BranchLocation {
  branch_number: number
  lat: number
  lon: number
  h3_id?: string
  score: number
  confidence: number
  area_name: string
  reasoning: string
  distance_to_nearest?: number | null
}

export interface MultiBranchResponse {
  category: string
  requested_branches: number
  recommended_branches: BranchLocation[]
  total_coverage_score: number
  optimization_summary: string
  constraints_applied: {
    min_distance_km: number
    min_score_threshold: number
    city: string
  }
  generated_at: string
}

// Business suggestion types
export interface BusinessRecommendation {
  category: string
  category_name: string
  suitability_score: number
  estimated_startup_cost: number
  estimated_monthly_revenue: number
  roi_months: number
  market_demand: string
  success_factors: string[]
  risks: string[]
  location_requirements: string
}

export interface BusinessRecommendationRequest {
  budget: number
  city: string
  lat?: number
  lon?: number
}

export interface BusinessRecommendationResponse {
  budget: number
  budget_category: 'low' | 'medium' | 'high'
  city: string
  location_specific: boolean
  recommendations: BusinessRecommendation[]
  general_advice: string
  generated_at: string
}

// User types
export interface User {
  id: string
  email: string
  subscription_tier: 'free' | 'pro' | 'business' | 'enterprise'
  api_quota_used: number
  api_quota_reset: string
  created_at: string
  updated_at: string
}

export interface UserUsage {
  current_period_usage: number
  quota_limit: number
  quota_reset_date: string
  usage_history: Array<{
    date: string
    endpoint: string
    count: number
  }>
}

// Auth types
export interface LoginRequest {
  email: string
  password: string
}

export interface RegisterRequest {
  email: string
  password: string
  confirm_password: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: User
}

// API types
export interface ApiResponse<T = unknown> {
  data: T
  message?: string
  success: boolean
}

export interface ApiError {
  error: {
    code: string
    message: string
    timestamp: string
    path: string
  }
}

// Business categories
export type BusinessCategory = 
  | 'coffee_shop'
  | 'restaurant'
  | 'laundry'
  | 'barbershop'
  | 'fried_chicken'

// Map modes
export type MapMode = 'single' | 'heatmap' | 'compare' | 'multi-branch'