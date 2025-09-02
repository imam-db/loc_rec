'use client'

import { useAuthStore } from '@/stores/auth-store'

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'

interface ApiRequestOptions extends RequestInit {
  requireAuth?: boolean
}

class AuthApiClient {
  private getAuthHeaders(): HeadersInit {
    const { token } = useAuthStore.getState()
    return token ? { 'Authorization': `Bearer ${token}` } : {}
  }

  async request(endpoint: string, options: ApiRequestOptions = {}): Promise<Response> {
    const { requireAuth = false, headers = {}, ...fetchOptions } = options
    
    const url = endpoint.startsWith('http') ? endpoint : `${BACKEND_URL}${endpoint}`
    
    const requestHeaders: HeadersInit = {
      'Content-Type': 'application/json',
      ...headers,
    }

    // Add auth headers if required or if token exists
    if (requireAuth || useAuthStore.getState().token) {
      Object.assign(requestHeaders, this.getAuthHeaders())
    }

    const response = await fetch(url, {
      ...fetchOptions,
      headers: requestHeaders,
    })

    // Handle 401 responses by clearing auth state
    if (response.status === 401) {
      const { logout } = useAuthStore.getState()
      logout()
      
      // Only throw if auth was required
      if (requireAuth) {
        throw new Error('Authentication required')
      }
    }

    return response
  }

  // Convenience methods
  async get(endpoint: string, options: ApiRequestOptions = {}) {
    return this.request(endpoint, { ...options, method: 'GET' })
  }

  async post(endpoint: string, data?: any, options: ApiRequestOptions = {}) {
    return this.request(endpoint, {
      ...options,
      method: 'POST',
      body: data ? JSON.stringify(data) : undefined,
    })
  }

  async put(endpoint: string, data?: any, options: ApiRequestOptions = {}) {
    return this.request(endpoint, {
      ...options,
      method: 'PUT',
      body: data ? JSON.stringify(data) : undefined,
    })
  }

  async delete(endpoint: string, options: ApiRequestOptions = {}) {
    return this.request(endpoint, { ...options, method: 'DELETE' })
  }

  // Protected API methods that require authentication
  async getProtected(endpoint: string, options: Omit<ApiRequestOptions, 'requireAuth'> = {}) {
    return this.get(endpoint, { ...options, requireAuth: true })
  }

  async postProtected(endpoint: string, data?: any, options: Omit<ApiRequestOptions, 'requireAuth'> = {}) {
    return this.post(endpoint, data, { ...options, requireAuth: true })
  }

  async putProtected(endpoint: string, data?: any, options: Omit<ApiRequestOptions, 'requireAuth'> = {}) {
    return this.put(endpoint, data, { ...options, requireAuth: true })
  }

  async deleteProtected(endpoint: string, options: Omit<ApiRequestOptions, 'requireAuth'> = {}) {
    return this.delete(endpoint, { ...options, requireAuth: true })
  }
}

export const authApi = new AuthApiClient()

// Helper function to check if user has sufficient quota before making API calls
export async function checkQuotaBeforeApiCall(): Promise<boolean> {
  const { isAuthenticated } = useAuthStore.getState()
  
  if (!isAuthenticated) {
    return true // Allow anonymous calls
  }

  try {
    const response = await authApi.getProtected('/api/v1/auth/quota')
    if (response.ok) {
      const quotaData = await response.json()
      return quotaData.quota_remaining > 0 || quotaData.quota_limit === -1 // -1 means unlimited
    }
    return false
  } catch (error) {
    console.error('Quota check failed:', error)
    return false
  }
}

// Wrapper for location API calls that checks quota and handles authentication
export async function makeLocationApiCall(
  endpoint: string, 
  params: Record<string, any> = {},
  options: ApiRequestOptions = {}
): Promise<Response> {
  const { isAuthenticated } = useAuthStore.getState()
  
  // Check quota for authenticated users
  if (isAuthenticated) {
    const hasQuota = await checkQuotaBeforeApiCall()
    if (!hasQuota) {
      throw new Error('API quota exceeded. Please upgrade your plan or wait for quota reset.')
    }
  }

  // Build query string
  const queryString = new URLSearchParams(params).toString()
  const url = queryString ? `${endpoint}?${queryString}` : endpoint

  // Make the API call
  if (isAuthenticated) {
    return authApi.getProtected(url, options)
  } else {
    return authApi.get(url, options)
  }
}