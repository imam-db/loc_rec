import { create } from 'zustand'
import { devtools, persist } from 'zustand/middleware'

export interface User {
  id: string
  email: string
  full_name?: string
  phone?: string
  company?: string
  business_type?: string
  subscription_tier: 'free' | 'pro' | 'business' | 'enterprise'
  api_quota_used: number
  api_quota_reset: string
  is_active: boolean
  is_verified: boolean
  created_at: string
  updated_at: string
  last_login?: string
}

export interface AuthState {
  // Auth state
  user: User | null
  token: string | null
  isAuthenticated: boolean
  isLoading: boolean
  
  // Actions
  setUser: (user: User | null) => void
  setToken: (token: string | null) => void
  setIsLoading: (isLoading: boolean) => void
  login: (user: User, token: string) => void
  logout: () => void
}

export const useAuthStore = create<AuthState>()(
  devtools(
    persist(
      (set) => ({
        // Initial state
        user: null,
        token: null,
        isAuthenticated: false,
        isLoading: false,

        // Actions
        setUser: (user) =>
          set(
            { user, isAuthenticated: !!user },
            false,
            'setUser'
          ),

        setToken: (token) =>
          set({ token }, false, 'setToken'),

        setIsLoading: (isLoading) =>
          set({ isLoading }, false, 'setIsLoading'),

        login: (user, token) =>
          set(
            {
              user,
              token,
              isAuthenticated: true,
              isLoading: false
            },
            false,
            'login'
          ),

        logout: () =>
          set(
            {
              user: null,
              token: null,
              isAuthenticated: false,
              isLoading: false
            },
            false,
            'logout'
          ),
      }),
      {
        name: 'auth-store',
        partialize: (state) => ({
          user: state.user,
          token: state.token,
          isAuthenticated: state.isAuthenticated
        })
      }
    ),
    {
      name: 'auth-store',
    }
  )
)