"use client"

import React, { useState, useCallback } from 'react'
import { RefreshCw, AlertTriangle } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { cn } from '@/lib/utils'

interface RetryWrapperProps {
  children: React.ReactNode
  onRetry: () => Promise<void> | void
  error?: Error | null
  loading?: boolean
  maxRetries?: number
  retryDelay?: number
  fallback?: React.ReactNode
  className?: string
}

export function RetryWrapper({
  children,
  onRetry,
  error,
  loading = false,
  maxRetries = 3,
  retryDelay = 1000,
  fallback,
  className
}: RetryWrapperProps) {
  const [retryCount, setRetryCount] = useState(0)
  const [isRetrying, setIsRetrying] = useState(false)

  const handleRetry = useCallback(async () => {
    if (retryCount >= maxRetries) return

    setIsRetrying(true)
    
    try {
      // Add delay before retry
      if (retryDelay > 0) {
        await new Promise(resolve => setTimeout(resolve, retryDelay))
      }
      
      await onRetry()
      setRetryCount(0) // Reset on successful retry
    } catch (error) {
      setRetryCount(prev => prev + 1)
    } finally {
      setIsRetrying(false)
    }
  }, [onRetry, retryCount, maxRetries, retryDelay])

  // Show error state
  if (error && !loading) {
    if (fallback) {
      return <>{fallback}</>
    }

    return (
      <Card className={cn('border-red-200 bg-red-50', className)}>
        <CardContent className="p-6">
          <div className="flex items-start space-x-3">
            <AlertTriangle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
            <div className="flex-1">
              <h3 className="font-medium text-red-800 mb-1">
                Terjadi Kesalahan
              </h3>
              <p className="text-sm text-red-700 mb-4">
                {error.message || 'Operasi gagal. Silakan coba lagi.'}
              </p>
              
              <div className="flex items-center space-x-3">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleRetry}
                  disabled={isRetrying || retryCount >= maxRetries}
                  className="border-red-300 text-red-700 hover:bg-red-100"
                >
                  {isRetrying ? (
                    <>
                      <RefreshCw className="w-4 h-4 mr-2 animate-spin" />
                      Mencoba Lagi...
                    </>
                  ) : (
                    <>
                      <RefreshCw className="w-4 h-4 mr-2" />
                      Coba Lagi
                    </>
                  )}
                </Button>
                
                {retryCount > 0 && (
                  <span className="text-xs text-red-600">
                    Percobaan {retryCount}/{maxRetries}
                  </span>
                )}
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  return <>{children}</>
}

// Hook for retry logic
export function useRetry(
  operation: () => Promise<void>,
  maxRetries = 3,
  retryDelay = 1000
) {
  const [error, setError] = useState<Error | null>(null)
  const [loading, setLoading] = useState(false)
  const [retryCount, setRetryCount] = useState(0)

  const execute = useCallback(async () => {
    setLoading(true)
    setError(null)

    try {
      await operation()
      setRetryCount(0) // Reset on success
    } catch (err) {
      setError(err as Error)
    } finally {
      setLoading(false)
    }
  }, [operation])

  const retry = useCallback(async () => {
    if (retryCount >= maxRetries) return

    setRetryCount(prev => prev + 1)
    
    // Add exponential backoff
    const delay = retryDelay * Math.pow(2, retryCount)
    await new Promise(resolve => setTimeout(resolve, delay))
    
    await execute()
  }, [execute, retryCount, maxRetries, retryDelay])

  return {
    execute,
    retry,
    error,
    loading,
    retryCount,
    canRetry: retryCount < maxRetries,
  }
}