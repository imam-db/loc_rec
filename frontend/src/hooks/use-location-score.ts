"use client"

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api, endpoints, handleApiError, BusinessCategory, ApiError } from '@/lib/api'
import { LocationScore } from '@/types'
import { AxiosError } from 'axios'

// Query key factory
export const locationKeys = {
  all: ['locations'] as const,
  score: (lat: number, lon: number, category: BusinessCategory) =>
    [...locationKeys.all, 'score', { lat, lon, category }] as const,
  heatmap: (city: string, category: BusinessCategory) =>
    [...locationKeys.all, 'heatmap', { city, category }] as const,
  compare: (locations: Array<{ lat: number; lon: number }>, category: BusinessCategory) =>
    [...locationKeys.all, 'compare', { locations, category }] as const,
}

// Get location score
export function useLocationScore(
  lat: number | null | undefined,
  lon: number | null | undefined,
  category: BusinessCategory | null | undefined,
  options: { enabled?: boolean } = {}
) {
  const { enabled = true } = options
  
  return useQuery({
    queryKey: lat && lon && category ? locationKeys.score(lat, lon, category) : [],
    queryFn: async (): Promise<LocationScore> => {
      if (!lat || !lon || !category) throw new Error('Koordinat dan kategori diperlukan')
      
      try {
        const response = await api.get(endpoints.locations.score, {
          params: { lat, lon, category }
        })
        return response.data
      } catch (error) {
        const axiosError = error as AxiosError<ApiError>
        const errorMessage = handleApiError(axiosError)
        throw new Error(errorMessage)
      }
    },
    enabled: enabled && lat !== null && lon !== null && category !== null,
    staleTime: 5 * 60 * 1000, // 5 minutes
  })
}

// Get heatmap data
export function useHeatmapData(city: string, category: BusinessCategory, enabled: boolean = true) {
  return useQuery({
    queryKey: locationKeys.heatmap(city, category),
    queryFn: async () => {
      try {
        const response = await api.get(endpoints.locations.heatmap, {
          params: { city, category }
        })
        return response.data
      } catch (error) {
        const axiosError = error as AxiosError<ApiError>
        const errorMessage = handleApiError(axiosError)
        throw new Error(errorMessage)
      }
    },
    enabled,
    staleTime: 10 * 60 * 1000, // 10 minutes
  })
}

// Compare locations
export function useCompareLocations() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: async ({
      locations,
      category
    }: {
      locations: Array<{ lat: number; lon: number }>
      category: BusinessCategory
    }) => {
      try {
        const response = await api.get(endpoints.locations.compare, {
          params: {
            locations: locations.map(loc => `${loc.lat},${loc.lon}`).join(';'),
            category
          }
        })
        return response.data
      } catch (error) {
        const axiosError = error as AxiosError<ApiError>
        const errorMessage = handleApiError(axiosError)
        throw new Error(errorMessage)
      }
    },
    onSuccess: (data, variables) => {
      // Cache individual location scores
      variables.locations.forEach((location, index) => {
        if (data.comparisons?.[index]) {
          queryClient.setQueryData(
            locationKeys.score(location.lat, location.lon, variables.category),
            data.comparisons[index].score
          )
        }
      })
    }
  })
}

// Prefetch location score
export function usePrefetchLocationScore() {
  const queryClient = useQueryClient()
  
  return (lat: number, lon: number, category: BusinessCategory) => {
    queryClient.prefetchQuery({
      queryKey: locationKeys.score(lat, lon, category),
      queryFn: async (): Promise<LocationScore> => {
        try {
          const response = await api.get(endpoints.locations.score, {
            params: { lat, lon, category }
          })
          return response.data
        } catch (error) {
          const axiosError = error as AxiosError<ApiError>
          const errorMessage = handleApiError(axiosError)
          throw new Error(errorMessage)
        }
      },
      staleTime: 5 * 60 * 1000,
    })
  }
}

// Invalidate location queries
export function useInvalidateLocationQueries() {
  const queryClient = useQueryClient()
  
  return () => {
    queryClient.invalidateQueries({ queryKey: locationKeys.all })
  }
}