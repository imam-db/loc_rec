// Location types
export interface Location {
  id: string
  lat: number
  lon: number
  address?: string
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
}

export interface HeatmapResponse {
  city: string
  category: string
  hex_scores: HeatmapData[]
  top_areas: TopArea[]
  metadata: HeatmapMetadata
}

export interface TopArea {
  name: string
  score: number
  description: string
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
export interface ComparisonResult {
  location: Location
  score: LocationScore
  pros: string[]
  cons: string[]
  recommendation: string
}

export interface ComparisonResponse {
  comparisons: ComparisonResult[]
  recommended_location: string
  summary: string
}

// Multi-branch types
export interface MultiBranchRequest {
  branch_count: number
  category: string
  city: string
  min_distance_km?: number
}

export interface MultiBranchResult {
  location: Location
  score: number
  reasoning: string
  coverage_area: string
}

export interface MultiBranchResponse {
  branches: MultiBranchResult[]
  total_coverage: number
  optimization_summary: string
}

// Business suggestion types
export interface BusinessRecommendation {
  category: string
  category_label: string
  startup_cost_range: string
  market_demand: number
  competition_level: string
  success_factors: string[]
  description: string
}

export interface BusinessSuggestionResponse {
  budget_category: 'low' | 'medium' | 'high'
  recommendations: BusinessRecommendation[]
  market_insights: string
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