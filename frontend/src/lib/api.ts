import axios, { AxiosError, AxiosResponse } from 'axios'
import { useAuthStore } from '@/stores/auth-store'

// API base configuration
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

// Create axios instance
export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = useAuthStore.getState().token
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response: AxiosResponse) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      useAuthStore.getState().logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// API endpoints
export const endpoints = {
  // Auth endpoints
  auth: {
    login: '/api/v1/auth/login',
    register: '/api/v1/auth/register',
    refresh: '/api/v1/auth/refresh',
    logout: '/api/v1/auth/logout',
  },
  
  // Location endpoints
  locations: {
    score: '/api/v1/locations/score',
    heatmap: '/api/v1/locations/heatmap',
    compare: '/api/v1/locations/compare',
    multiBranch: '/api/v1/locations/multi-branch',
    suggest: '/api/v1/locations/suggest',
  },
  
  // User endpoints
  users: {
    profile: '/api/v1/users/profile',
    usage: '/api/v1/users/usage',
    savedAnalyses: '/api/v1/users/saved-analyses',
  },
}

// API response types
export interface ApiResponse<T = Record<string, unknown>> {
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

// Helper function for handling API errors
export const handleApiError = (error: AxiosError<ApiError>) => {
  if (error.response?.data?.error) {
    return error.response.data.error.message
  }
  
  if (error.code === 'ECONNABORTED') {
    return 'Request timeout. Please try again.'
  }
  
  if (!error.response) {
    return 'Network error. Please check your connection.'
  }
  
  return 'An unexpected error occurred. Please try again.'
}

// Business category options
export const BUSINESS_CATEGORIES = [
  { value: 'coffee_shop', label: 'Kedai Kopi' },
  { value: 'restaurant', label: 'Restoran' },
  { value: 'laundry', label: 'Laundry' },
  { value: 'barbershop', label: 'Barbershop' },
  { value: 'fried_chicken', label: 'Ayam Goreng' },
] as const

export type BusinessCategory = typeof BUSINESS_CATEGORIES[number]['value']