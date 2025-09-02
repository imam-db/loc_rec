import { useMutation } from '@tanstack/react-query'
import { ApiClient } from '@/lib/api-client'
import { BusinessRecommendationRequest, BusinessRecommendationResponse } from '@/types'

export function useBusinessRecommendations() {
  const recommendationMutation = useMutation({
    mutationFn: (request: BusinessRecommendationRequest) => 
      ApiClient.getBusinessRecommendations(request),
    onError: (error) => {
      console.error('Business recommendation error:', error)
    }
  })

  const getRecommendations = (request: BusinessRecommendationRequest) => {
    // Validate request
    if (!request.budget || request.budget < 10_000_000) {
      throw new Error('Budget must be at least Rp 10,000,000')
    }

    if (request.budget > 1_000_000_000) {
      throw new Error('Budget cannot exceed Rp 1,000,000,000')
    }

    if (!request.city) {
      throw new Error('City is required')
    }

    // Validate coordinates if provided
    if (request.lat !== undefined || request.lon !== undefined) {
      if (request.lat === undefined || request.lon === undefined) {
        throw new Error('Both latitude and longitude must be provided')
      }

      if (request.lat < -90 || request.lat > 90) {
        throw new Error('Latitude must be between -90 and 90')
      }

      if (request.lon < -180 || request.lon > 180) {
        throw new Error('Longitude must be between -180 and 180')
      }
    }

    return recommendationMutation.mutate(request)
  }

  return {
    getRecommendations,
    isLoading: recommendationMutation.isPending,
    recommendations: recommendationMutation.data,
    error: recommendationMutation.error,
    resetRecommendations: recommendationMutation.reset
  }
}