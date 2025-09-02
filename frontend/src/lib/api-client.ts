import { api, handleApiError } from './api'
import { 
  LocationInput, 
  ComparisonResponse, 
  MultiBranchRequest, 
  MultiBranchResponse,
  BusinessRecommendationRequest,
  BusinessRecommendationResponse
} from '@/types'

export class ApiClient {
  /**
   * Compare multiple locations for a specific business category
   */
  static async compareLocations(
    locations: LocationInput[],
    category: string
  ): Promise<ComparisonResponse> {
    try {
      const locationsParam = JSON.stringify(locations)
      const response = await api.get('/api/v1/locations/compare', {
        params: {
          locations: locationsParam,
          category
        }
      })
      return response.data
    } catch (error: any) {
      throw new Error(handleApiError(error))
    }
  }

  /**
   * Optimize multi-branch placement with distance constraints
   */
  static async optimizeMultiBranch(
    request: MultiBranchRequest
  ): Promise<MultiBranchResponse> {
    try {
      const response = await api.post('/api/v1/locations/multi-branch', request)
      return response.data
    } catch (error: any) {
      throw new Error(handleApiError(error))
    }
  }

  /**
   * Get business category recommendations based on budget
   */
  static async getBusinessRecommendations(
    request: BusinessRecommendationRequest
  ): Promise<BusinessRecommendationResponse> {
    try {
      const response = await api.post('/api/v1/locations/suggest', request)
      return response.data
    } catch (error: any) {
      throw new Error(handleApiError(error))
    }
  }
}