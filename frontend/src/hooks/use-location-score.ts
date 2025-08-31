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
      if (!lat || !lon || !category) throw new Error('Coordinates and category required')
      
      const response = await api.get(endpoints.locations.score, {
        params: { lat, lon, category }
      })
      return response.data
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
      const response = await api.get(endpoints.locations.heatmap, {
        params: { city, category }
      })
      return response.data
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
      const response = await api.get(endpoints.locations.compare, {
        params: {
          locations: locations.map(loc => `${loc.lat},${loc.lon}`).join(';'),
          category
        }
      })
      return response.data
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
    },
    onError: (error: AxiosError<ApiError>) => {
      console.error('Compare locations error:', handleApiError(error))
    }
  })
}

// Multi-branch optimization
export function useMultiBranchOptimization() {
  return useMutation({
    mutationFn: async ({
      branchCount,
      category,
      city = 'surabaya'
    }: {
      branchCount: number
      category: BusinessCategory
      city?: string
    }) => {
      const response = await api.post(endpoints.locations.multiBranch, {
        branch_count: branchCount,
        category,
        city
      })
      return response.data
    },
    onError: (error: AxiosError<ApiError>) => {
      console.error('Multi-branch optimization error:', handleApiError(error))
    }
  })
}

// Business suggestions
export function useBusinessSuggestions() {
  return useMutation({
    mutationFn: async ({ budget }: { budget: number }) => {
      const response = await api.get(endpoints.locations.suggest, {
        params: { budget }
      })
      return response.data
    },
    onError: (error: AxiosError<ApiError>) => {
      console.error('Business suggestions error:', handleApiError(error))
    }
  })
}