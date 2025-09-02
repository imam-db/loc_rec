'use client'

import { useEffect, useCallback } from 'react'
import { useRouter } from 'next/navigation'
import { useAuthStore } from '@/stores/auth-store'
import { useToast } from '@/hooks/use-toast'

interface LoginCredentials {
  email: string
  password: string
}

interface RegisterData {
  email: string
  password: string
  full_name: string
  phone?: string
  company?: string
  business_type?: string
}

export function useAuth() {
  const { user, token, isAuthenticated, setUser, setToken, login, logout, setIsLoading } = useAuthStore()
  const { toast } = useToast()
  const router = useRouter()

  // Check token expiration and refresh if needed
  const checkTokenExpiration = useCallback(async () => {
    if (!token) return false

    try {
      // Decode JWT to check expiration (simple check without library)
      const payload = JSON.parse(atob(token.split('.')[1]))
      const currentTime = Date.now() / 1000

      // If token expires in less than 5 minutes, try to refresh
      if (payload.exp - currentTime < 300) {
        return await refreshToken()
      }

      return true
    } catch (error) {
      console.error('Token validation error:', error)
      logout()
      return false
    }
  }, [token, logout])

  // Refresh token
  const refreshToken = useCallback(async (): Promise<boolean> => {
    if (!token) return false

    try {
      const response = await fetch('/api/auth/refresh', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })

      if (response.ok) {
        const data = await response.json()
        setToken(data.access_token)
        return true
      } else {
        // Refresh failed, logout user
        logout()
        return false
      }
    } catch (error) {
      console.error('Token refresh error:', error)
      logout()
      return false
    }
  }, [token, setToken, logout])

  // Login function
  const loginUser = useCallback(async (credentials: LoginCredentials): Promise<boolean> => {
    setIsLoading(true)

    try {
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(credentials),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Login failed')
      }

      login(data.user, data.access_token)

      toast({
        title: 'Login successful',
        description: 'Welcome back!',
      })

      return true
    } catch (error) {
      console.error('Login error:', error)
      toast({
        title: 'Login failed',
        description: error instanceof Error ? error.message : 'Please check your credentials and try again',
        variant: 'destructive',
      })
      return false
    } finally {
      setIsLoading(false)
    }
  }, [login, setIsLoading, toast])

  // Register function
  const registerUser = useCallback(async (userData: RegisterData): Promise<boolean> => {
    setIsLoading(true)

    try {
      const response = await fetch('/api/auth/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(userData),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Registration failed')
      }

      toast({
        title: 'Registration successful',
        description: 'Your account has been created. Please sign in to continue.',
      })

      return true
    } catch (error) {
      console.error('Registration error:', error)
      toast({
        title: 'Registration failed',
        description: error instanceof Error ? error.message : 'Please try again',
        variant: 'destructive',
      })
      return false
    } finally {
      setIsLoading(false)
    }
  }, [setIsLoading, toast])

  // Logout function
  const logoutUser = useCallback(async () => {
    try {
      if (token) {
        await fetch('/api/auth/logout', {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`
          }
        })
      }
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      logout()
      router.push('/auth/login')
    }
  }, [token, logout, router])

  // Get current user profile
  const getCurrentUser = useCallback(async () => {
    if (!token) return null

    try {
      const response = await fetch('/api/auth/me', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })

      if (response.ok) {
        const userData = await response.json()
        setUser(userData)
        return userData
      } else {
        // Token might be invalid
        logout()
        return null
      }
    } catch (error) {
      console.error('Get user error:', error)
      logout()
      return null
    }
  }, [token, setUser, logout])

  // Check if user has sufficient quota
  const checkQuota = useCallback(async (): Promise<boolean> => {
    if (!token) return false

    try {
      const response = await fetch('/api/auth/quota', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })

      if (response.ok) {
        const quotaData = await response.json()
        return quotaData.quota_remaining > 0
      }

      return false
    } catch (error) {
      console.error('Quota check error:', error)
      return false
    }
  }, [token])

  // Protected API call wrapper
  const makeAuthenticatedRequest = useCallback(async (
    url: string,
    options: RequestInit = {}
  ): Promise<Response> => {
    // Check and refresh token if needed
    const tokenValid = await checkTokenExpiration()
    if (!tokenValid) {
      throw new Error('Authentication required')
    }

    const authHeaders = {
      ...options.headers,
      'Authorization': `Bearer ${token}`
    }

    const response = await fetch(url, {
      ...options,
      headers: authHeaders
    })

    // If unauthorized, try to refresh token once
    if (response.status === 401) {
      const refreshed = await refreshToken()
      if (refreshed) {
        // Retry with new token
        const retryHeaders = {
          ...options.headers,
          'Authorization': `Bearer ${token}`
        }
        return fetch(url, {
          ...options,
          headers: retryHeaders
        })
      } else {
        throw new Error('Authentication failed')
      }
    }

    return response
  }, [token, checkTokenExpiration, refreshToken])

  // Auto-refresh token on app load
  useEffect(() => {
    if (token && isAuthenticated) {
      checkTokenExpiration()
      getCurrentUser()
    }
  }, [token, isAuthenticated, checkTokenExpiration, getCurrentUser])

  // Set up periodic token refresh (every 10 minutes)
  useEffect(() => {
    if (!token || !isAuthenticated) return

    const interval = setInterval(() => {
      checkTokenExpiration()
    }, 10 * 60 * 1000) // 10 minutes

    return () => clearInterval(interval)
  }, [token, isAuthenticated, checkTokenExpiration])

  return {
    user,
    token,
    isAuthenticated,
    loginUser,
    registerUser,
    logoutUser,
    getCurrentUser,
    checkQuota,
    makeAuthenticatedRequest,
    refreshToken
  }
}