"use client"

import { useState, useCallback } from 'react'
import { AxiosError } from 'axios'
import { apiCallWithRetry, getErrorMessage, showErrorMessage, showSuccessMessage } from '@/lib/api-client-enhanced'
import { showNotification } from '@/components/ui/notifications'
import { useOnlineStatus } from './use-online-status'

interface ApiCallOptions {
  showSuccessMessage?: boolean | string
  showErrorMessage?: boolean
  retries?: number
  retryDelay?: number
  loadingMessage?: string
  successMessage?: string
  onSuccess?: (data: any) => void
  onError?: (error: AxiosError) => void
}

export function useApiWithFeedback() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<AxiosError | null>(null)
  const isOnline = useOnlineStatus()

  const execute = useCallback(async <T>(
    apiCall: () => Promise<{ data: T }>,
    options: ApiCallOptions = {}
  ): Promise<T | null> => {
    const {
      showSuccessMessage: showSuccess = false,
      showErrorMessage: showError = true,
      retries = 3,
      retryDelay = 1000,
      loadingMessage,
      successMessage,
      onSuccess,
      onError,
    } = options

    // Check online status
    if (!isOnline) {
      const offlineError = new Error('Tidak ada koneksi internet') as AxiosError
      setError(offlineError)
      
      if (showError) {
        showNotification({
          title: 'Tidak Ada Koneksi',
          description: 'Silakan periksa koneksi internet Anda dan coba lagi.',
          type: 'error',
        })
      }
      
      onError?.(offlineError)
      return null
    }

    setLoading(true)
    setError(null)

    // Show loading message if provided
    let loadingToast: any = null
    if (loadingMessage) {
      loadingToast = showNotification({
        title: 'Memproses...',
        description: loadingMessage,
        type: 'info',
        duration: Infinity,
      })
    }

    try {
      const result = await apiCallWithRetry(apiCall, {
        retries,
        retryDelay,
      })

      // Dismiss loading toast
      if (loadingToast) {
        loadingToast.dismiss()
      }

      // Show success message
      if (showSuccess) {
        const message = typeof showSuccess === 'string' 
          ? showSuccess 
          : successMessage || 'Operasi berhasil'
        
        showSuccessMessage(message)
      }

      onSuccess?.(result)
      return result

    } catch (err) {
      const axiosError = err as AxiosError
      setError(axiosError)

      // Dismiss loading toast
      if (loadingToast) {
        loadingToast.dismiss()
      }

      // Show error message
      if (showError) {
        showErrorMessage(axiosError)
      }

      onError?.(axiosError)
      return null

    } finally {
      setLoading(false)
    }
  }, [isOnline])

  const retry = useCallback(async <T>(
    apiCall: () => Promise<{ data: T }>,
    options: ApiCallOptions = {}
  ) => {
    return execute(apiCall, options)
  }, [execute])

  return {
    execute,
    retry,
    loading,
    error,
    isOnline,
  }
}

// Specialized hooks for common operations
export function useLocationAnalysis() {
  const { execute, loading, error } = useApiWithFeedback()

  const analyzeLocation = useCallback(async (
    latitude: number,
    longitude: number,
    category: string
  ) => {
    return execute(
      () => import('@/lib/api-client').then(({ apiClient }) => 
        apiClient.get('/api/v1/locations/score', {
          params: { latitude, longitude, category }
        })
      ),
      {
        loadingMessage: 'Menganalisis lokasi...',
        successMessage: 'Analisis lokasi selesai',
        showSuccessMessage: true,
      }
    )
  }, [execute])

  return {
    analyzeLocation,
    loading,
    error,
  }
}

export function useHeatmapData() {
  const { execute, loading, error } = useApiWithFeedback()

  const loadHeatmap = useCallback(async (
    category: string,
    bounds?: { north: number; south: number; east: number; west: number }
  ) => {
    return execute(
      () => import('@/lib/api-client').then(({ apiClient }) => 
        apiClient.get('/api/v1/locations/heatmap', {
          params: { category, ...bounds }
        })
      ),
      {
        loadingMessage: 'Memuat data heatmap...',
        retries: 2, // Fewer retries for heatmap data
      }
    )
  }, [execute])

  return {
    loadHeatmap,
    loading,
    error,
  }
}

export function useLocationComparison() {
  const { execute, loading, error } = useApiWithFeedback()

  const compareLocations = useCallback(async (
    locations: Array<{ latitude: number; longitude: number; name?: string }>,
    category: string
  ) => {
    return execute(
      () => import('@/lib/api-client').then(({ apiClient }) => 
        apiClient.post('/api/v1/locations/compare', {
          locations,
          category
        })
      ),
      {
        loadingMessage: `Membandingkan ${locations.length} lokasi...`,
        successMessage: `Perbandingan ${locations.length} lokasi selesai`,
        showSuccessMessage: true,
      }
    )
  }, [execute])

  return {
    compareLocations,
    loading,
    error,
  }
}

export function useMultiBranchOptimization() {
  const { execute, loading, error } = useApiWithFeedback()

  const optimizeBranches = useCallback(async (
    branchCount: number,
    category: string,
    bounds?: { north: number; south: number; east: number; west: number }
  ) => {
    return execute(
      () => import('@/lib/api-client').then(({ apiClient }) => 
        apiClient.post('/api/v1/locations/multi-branch', {
          branch_count: branchCount,
          category,
          bounds
        })
      ),
      {
        loadingMessage: `Mengoptimalkan ${branchCount} lokasi cabang...`,
        successMessage: `Optimasi ${branchCount} cabang selesai`,
        showSuccessMessage: true,
        retries: 1, // Complex operations get fewer retries
        retryDelay: 2000,
      }
    )
  }, [execute])

  return {
    optimizeBranches,
    loading,
    error,
  }
}

export function useBusinessRecommendations() {
  const { execute, loading, error } = useApiWithFeedback()

  const getRecommendations = useCallback(async (
    latitude: number,
    longitude: number,
    budget: number
  ) => {
    return execute(
      () => import('@/lib/api-client').then(({ apiClient }) => 
        apiClient.get('/api/v1/locations/suggest', {
          params: { latitude, longitude, budget }
        })
      ),
      {
        loadingMessage: 'Mencari rekomendasi bisnis...',
        successMessage: 'Rekomendasi bisnis berhasil dibuat',
        showSuccessMessage: true,
      }
    )
  }, [execute])

  return {
    getRecommendations,
    loading,
    error,
  }
}

// Hook for handling form submissions with feedback
export function useFormSubmission() {
  const { execute, loading, error } = useApiWithFeedback()

  const submitForm = useCallback(async <T>(
    apiCall: () => Promise<{ data: T }>,
    options: {
      successMessage?: string
      loadingMessage?: string
      onSuccess?: (data: T) => void
      resetForm?: () => void
    } = {}
  ) => {
    const result = await execute(apiCall, {
      loadingMessage: options.loadingMessage || 'Menyimpan data...',
      successMessage: options.successMessage || 'Data berhasil disimpan',
      showSuccessMessage: true,
      onSuccess: (data) => {
        options.onSuccess?.(data)
        options.resetForm?.()
      },
    })

    return result
  }, [execute])

  return {
    submitForm,
    loading,
    error,
  }
}

// Hook for handling file operations
export function useFileOperations() {
  const { execute, loading, error } = useApiWithFeedback()

  const uploadFile = useCallback(async (
    file: File,
    endpoint: string,
    onProgress?: (progress: number) => void
  ) => {
    const formData = new FormData()
    formData.append('file', file)

    return execute(
      () => import('@/lib/api-client').then(({ apiClient }) => 
        apiClient.post(endpoint, formData, {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
          onUploadProgress: (progressEvent) => {
            if (progressEvent.total) {
              const progress = (progressEvent.loaded / progressEvent.total) * 100
              onProgress?.(progress)
            }
          },
        })
      ),
      {
        loadingMessage: `Mengunggah ${file.name}...`,
        successMessage: 'File berhasil diunggah',
        showSuccessMessage: true,
        retries: 1, // File uploads typically shouldn't be retried
      }
    )
  }, [execute])

  const downloadFile = useCallback(async (
    endpoint: string,
    filename: string
  ) => {
    return execute(
      () => import('@/lib/api-client').then(({ apiClient }) => 
        apiClient.get(endpoint, {
          responseType: 'blob',
        })
      ),
      {
        loadingMessage: `Mengunduh ${filename}...`,
        successMessage: 'File berhasil diunduh',
        showSuccessMessage: true,
        onSuccess: (data) => {
          // Create download link
          const url = window.URL.createObjectURL(new Blob([data]))
          const link = document.createElement('a')
          link.href = url
          link.setAttribute('download', filename)
          document.body.appendChild(link)
          link.click()
          link.remove()
          window.URL.revokeObjectURL(url)
        },
      }
    )
  }, [execute])

  return {
    uploadFile,
    downloadFile,
    loading,
    error,
  }
}