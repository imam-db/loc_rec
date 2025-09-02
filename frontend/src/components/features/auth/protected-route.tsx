'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { useAuthStore } from '@/stores/auth-store'
import { useAuth } from '@/hooks/use-auth'

interface ProtectedRouteProps {
  children: React.ReactNode
  requiredTier?: 'free' | 'pro' | 'business' | 'enterprise'
  fallbackPath?: string
  loadingComponent?: React.ReactNode
}

const tierLevels = {
  free: 0,
  pro: 1,
  business: 2,
  enterprise: 3
}

export function ProtectedRoute({ 
  children, 
  requiredTier = 'free',
  fallbackPath = '/auth/login',
  loadingComponent
}: ProtectedRouteProps) {
  const { user, isAuthenticated, token } = useAuthStore()
  const { getCurrentUser } = useAuth()
  const router = useRouter()
  const [isLoading, setIsLoading] = useState(true)
  const [hasAccess, setHasAccess] = useState(false)

  useEffect(() => {
    const checkAccess = async () => {
      setIsLoading(true)

      // If no token, redirect to login
      if (!token) {
        router.push(fallbackPath)
        return
      }

      // If authenticated but no user data, try to fetch it
      if (isAuthenticated && !user) {
        const userData = await getCurrentUser()
        if (!userData) {
          router.push(fallbackPath)
          return
        }
      }

      // If not authenticated, redirect to login
      if (!isAuthenticated || !user) {
        router.push(fallbackPath)
        return
      }

      // Check subscription tier access
      const userTierLevel = tierLevels[user.subscription_tier as keyof typeof tierLevels] ?? 0
      const requiredTierLevel = tierLevels[requiredTier]

      if (userTierLevel < requiredTierLevel) {
        // User doesn't have required tier, redirect to upgrade page
        router.push('/upgrade')
        return
      }

      // User has access
      setHasAccess(true)
      setIsLoading(false)
    }

    checkAccess()
  }, [token, isAuthenticated, user, requiredTier, router, fallbackPath, getCurrentUser])

  if (isLoading) {
    if (loadingComponent) {
      return <>{loadingComponent}</>
    }

    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading...</p>
        </div>
      </div>
    )
  }

  if (!hasAccess) {
    return null // Will redirect, so don't render anything
  }

  return <>{children}</>
}

// Higher-order component version
export function withProtectedRoute<P extends object>(
  Component: React.ComponentType<P>,
  options?: Omit<ProtectedRouteProps, 'children'>
) {
  return function ProtectedComponent(props: P) {
    return (
      <ProtectedRoute {...options}>
        <Component {...props} />
      </ProtectedRoute>
    )
  }
}