"use client"

import { useState, useCallback } from "react"
import { useQuery } from "@tanstack/react-query"
import { api, endpoints } from "@/lib/api"
import { HeatmapResponse, HeatmapData, TopArea } from "@/types"

interface UseHeatmapOptions {
  city: string
  category: string
  enabled?: boolean
}

interface UseHeatmapReturn {
  data: HeatmapData[]
  topAreas: TopArea[]
  metadata: {
    totalHexes: number
    avgScore: number
    maxScore: number
    minScore: number
    generatedAt: string
  } | null
  isLoading: boolean
  error: Error | null
  refetch: () => void
  opacity: number
  setOpacity: (opacity: number) => void
  isVisible: boolean
  setIsVisible: (visible: boolean) => void
}

export function useHeatmap({ 
  city, 
  category, 
  enabled = true 
}: UseHeatmapOptions): UseHeatmapReturn {
  const [opacity, setOpacity] = useState(0.7)
  const [isVisible, setIsVisible] = useState(true)

  const {
    data: response,
    isLoading,
    error,
    refetch
  } = useQuery({
    queryKey: ['heatmap', city, category],
    queryFn: async (): Promise<HeatmapResponse> => {
      const result = await api.get(endpoints.locations.heatmap, {
        params: { city, category }
      })
      return result.data
    },
    enabled: enabled && !!category && !!city,
    staleTime: 5 * 60 * 1000, // 5 minutes
    gcTime: 10 * 60 * 1000, // 10 minutes
    retry: 2,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
  })

  const handleRefetch = useCallback(() => {
    refetch()
  }, [refetch])

  return {
    data: response?.hex_scores || [],
    topAreas: response?.top_areas || [],
    metadata: response?.metadata ? {
      totalHexes: response.metadata.total_hexes,
      avgScore: response.metadata.avg_score,
      maxScore: response.metadata.max_score,
      minScore: response.metadata.min_score,
      generatedAt: response.metadata.generated_at,
    } : null,
    isLoading,
    error: error as Error | null,
    refetch: handleRefetch,
    opacity,
    setOpacity,
    isVisible,
    setIsVisible,
  }
}