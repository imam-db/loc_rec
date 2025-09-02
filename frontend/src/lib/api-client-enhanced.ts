import axios, { AxiosError, AxiosResponse, AxiosRequestConfig } from 'axios'
import { useAuthStore } from '@/stores/auth-store'
import { toast } from '@/hooks/use-toast'

// Enhanced API configuration
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

// Retry configuration
interface RetryConfig {
  retries: number
  retryDelay: number
  retryCondition?: (error: AxiosError) => boolean
}

const defaultRetryConfig: RetryConfig = {
  retries: 3,
  retryDelay: 1000,
  retryCondition: (error: AxiosError) => {
    // Retry on network errors, timeouts, and 5xx server errors
    return (
      !error.response ||
      error.code === 'ECONNABORTED' ||
      (error.response.status >= 500 && error.response.status < 600)
    )
  },
}

// Create enhanced axios instance
export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    const token = useAuthStore.getState().token
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    
    // Add request timestamp for performance monitoring
    config.metadata = { startTime: Date.now() }
    
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor with enhanced error handling
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    // Log response time in development
    if (process.env.NODE_ENV === 'development' && response.config.metadata) {
      const duration = Date.now() - response.config.metadata.startTime
      console.log(`API ${response.config.method?.toUpperCase()} ${response.config.url}: ${duration}ms`)
    }
    
    return response
  },
  async (error: AxiosError) => {
    const originalRequest = error.config as AxiosRequestConfig & { _retry?: boolean }

    // Handle authentication errors
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      
      try {
        // Try to refresh token
        const refreshToken = useAuthStore.getState().refreshToken
        if (refreshToken) {
          const response = await axios.post(`${API_BASE_URL}/api/v1/auth/refresh`, {
            refresh_token: refreshToken
          })
          
          const { access_token } = response.data
          useAuthStore.getState().setToken(access_token)
          
          // Retry original request with new token
          if (originalRequest.headers) {
            originalRequest.headers.Authorization = `Bearer ${access_token}`
          }
          return apiClient(originalRequest)
        }
      } catch (refreshError) {
        // Refresh failed, logout user
        useAuthStore.getState().logout()
        window.location.href = '/login'
        return Promise.reject(refreshError)
      }
    }

    // Handle rate limiting
    if (error.response?.status === 429) {
      const retryAfter = error.response.headers['retry-after']
      const delay = retryAfter ? parseInt(retryAfter) * 1000 : 5000
      
      toast({
        title: "Terlalu Banyak Permintaan",
        description: `Silakan tunggu ${Math.ceil(delay / 1000)} detik sebelum mencoba lagi.`,
        variant: "destructive",
      })
      
      // Wait and retry
      await new Promise(resolve => setTimeout(resolve, delay))
      return apiClient(originalRequest)
    }

    return Promise.reject(error)
  }
)

// Enhanced API call wrapper with retry logic
export async function apiCallWithRetry<T>(
  apiCall: () => Promise<AxiosResponse<T>>,
  retryConfig: Partial<RetryConfig> = {}
): Promise<T> {
  const config = { ...defaultRetryConfig, ...retryConfig }
  let lastError: AxiosError

  for (let attempt = 0; attempt <= config.retries; attempt++) {
    try {
      const response = await apiCall()
      return response.data
    } catch (error) {
      lastError = error as AxiosError
      
      // Don't retry if it's the last attempt or retry condition is not met
      if (attempt === config.retries || !config.retryCondition?.(lastError)) {
        break
      }
      
      // Calculate delay with exponential backoff
      const delay = config.retryDelay * Math.pow(2, attempt)
      console.log(`API call failed, retrying in ${delay}ms... (attempt ${attempt + 1}/${config.retries})`)
      
      await new Promise(resolve => setTimeout(resolve, delay))
    }
  }
  
  throw lastError
}

// Error message mapping
export const getErrorMessage = (error: AxiosError): string => {
  // Network errors
  if (!error.response) {
    if (error.code === 'ECONNABORTED') {
      return 'Permintaan timeout. Silakan periksa koneksi internet Anda dan coba lagi.'
    }
    return 'Tidak dapat terhubung ke server. Silakan periksa koneksi internet Anda.'
  }

  // Server errors with custom messages
  if (error.response.data && typeof error.response.data === 'object') {
    const errorData = error.response.data as any
    
    if (errorData.error?.message) {
      return errorData.error.message
    }
    
    if (errorData.detail) {
      return Array.isArray(errorData.detail) 
        ? errorData.detail.map((d: any) => d.msg || d).join(', ')
        : errorData.detail
    }
    
    if (errorData.message) {
      return errorData.message
    }
  }

  // HTTP status code based messages
  switch (error.response.status) {
    case 400:
      return 'Permintaan tidak valid. Silakan periksa data yang Anda masukkan.'
    case 401:
      return 'Sesi Anda telah berakhir. Silakan login kembali.'
    case 403:
      return 'Anda tidak memiliki izin untuk mengakses fitur ini.'
    case 404:
      return 'Data yang diminta tidak ditemukan.'
    case 409:
      return 'Data sudah ada atau terjadi konflik.'
    case 422:
      return 'Data yang dikirim tidak valid.'
    case 429:
      return 'Terlalu banyak permintaan. Silakan tunggu sebentar.'
    case 500:
      return 'Terjadi kesalahan pada server. Tim kami sedang menangani masalah ini.'
    case 502:
    case 503:
    case 504:
      return 'Server sedang mengalami gangguan. Silakan coba lagi dalam beberapa menit.'
    default:
      return 'Terjadi kesalahan yang tidak terduga. Silakan coba lagi.'
  }
}

// Success message helper
export const showSuccessMessage = (message: string) => {
  toast({
    title: "Berhasil",
    description: message,
    variant: "default",
  })
}

// Error message helper
export const showErrorMessage = (error: AxiosError | string) => {
  const message = typeof error === 'string' ? error : getErrorMessage(error)
  
  toast({
    title: "Terjadi Kesalahan",
    description: message,
    variant: "destructive",
  })
}

// Loading state helper
export const createLoadingToast = (message: string) => {
  return toast({
    title: "Memproses...",
    description: message,
    duration: Infinity, // Keep until manually dismissed
  })
}

// API endpoints (enhanced from existing)
export const endpoints = {
  auth: {
    login: '/api/v1/auth/login',
    register: '/api/v1/auth/register',
    refresh: '/api/v1/auth/refresh',
    logout: '/api/v1/auth/logout',
    me: '/api/v1/auth/me',
  },
  
  locations: {
    score: '/api/v1/locations/score',
    heatmap: '/api/v1/locations/heatmap',
    compare: '/api/v1/locations/compare',
    multiBranch: '/api/v1/locations/multi-branch',
    suggest: '/api/v1/locations/suggest',
  },
  
  users: {
    profile: '/api/v1/users/profile',
    usage: '/api/v1/users/usage',
    savedAnalyses: '/api/v1/users/saved-analyses',
  },
  
  admin: {
    health: '/api/v1/admin/health',
    analytics: '/api/v1/admin/analytics',
  },
}

// Type definitions
export interface ApiResponse<T = any> {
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

// Extend AxiosRequestConfig to include metadata
declare module 'axios' {
  interface AxiosRequestConfig {
    metadata?: {
      startTime: number
    }
  }
}