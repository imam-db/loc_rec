import { api, handleApiError } from './api'
import { checkQuotaBeforeApiCall } from './auth-api'
import { 
  LocationInput, 
  ComparisonResponse, 
  MultiBranchRequest, 
  MultiBranchResponse,
  BusinessRecommendationRequest,
  BusinessRecommendationResponse
} from '@/types'
import { useAuthStore } from '@/stores/auth-store'

export class ApiClient {
  /**
   * Check quota before making API calls for authenticated users
   */
  private static async checkQuota(): Promise<void> {
    const { isAuthenticated } = useAuthStore.getState()
    
    if (isAuthenticated) {
      const hasQuota = await checkQuotaBeforeApiCall()
      if (!hasQuota) {
        throw new Error('API quota exceeded. Please upgrade your plan or wait for quota reset.')
      }
    }
  }

  /**
   * Compare multiple locations for a specific business category
   */
  static async compareLocations(
    locations: LocationInput[],
    category: string
  ): Promise<ComparisonResponse> {
    try {
      await this.checkQuota()
      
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
      await this.checkQuota()
      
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
      await this.checkQuota()
      
      const response = await api.post('/api/v1/locations/suggest', request)
      return response.data
    } catch (error: any) {
      throw new Error(handleApiError(error))
    }
  }
}