"use client"

import { QueryClient } from '@tanstack/react-query'

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000, // 5 minutes
      gcTime: 10 * 60 * 1000, // 10 minutes (formerly cacheTime)
      retry: (failureCount, error: unknown) => {
        // Don't retry on 4xx errors except 408, 429
        const axiosError = error as { response?: { status?: number } }
        const status = axiosError?.response?.status
        if (status && status >= 400 && status < 500) {
          if (status === 408 || status === 429) {
            return failureCount < 2
          }
          return false
        }
        // Retry on network errors and 5xx errors
        return failureCount < 3
      },
      retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
    },
    mutations: {
      retry: (failureCount, error: unknown) => {
        // Don't retry mutations on client errors
        const axiosError = error as { response?: { status?: number } }
        const status = axiosError?.response?.status
        if (status && status >= 400 && status < 500) {
          return false
        }
        return failureCount < 2
      },
    },
  },
})