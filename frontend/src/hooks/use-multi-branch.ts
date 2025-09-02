import { useMutation } from '@tanstack/react-query'
import { ApiClient } from '@/lib/api-client'
import { MultiBranchRequest, MultiBranchResponse } from '@/types'

export function useMultiBranch() {
  const multiBranchMutation = useMutation({
    mutationFn: (request: MultiBranchRequest) => ApiClient.optimizeMultiBranch(request),
    onError: (error) => {
      console.error('Multi-branch optimization error:', error)
    }
  })

  const optimizeBranches = (request: MultiBranchRequest) => {
    // Validate request
    if (request.branch_count < 2 || request.branch_count > 20) {
      throw new Error('Branch count must be between 2 and 20')
    }

    if (!request.category || !request.city) {
      throw new Error('Category and city are required')
    }

    // Set defaults
    const optimizedRequest: MultiBranchRequest = {
      ...request,
      min_distance_km: request.min_distance_km || 1.5,
      min_score_threshold: request.min_score_threshold || 60
    }

    return multiBranchMutation.mutate(optimizedRequest)
  }

  return {
    optimizeBranches,
    isOptimizing: multiBranchMutation.isPending,
    optimizationResult: multiBranchMutation.data,
    optimizationError: multiBranchMutation.error,
    resetOptimization: multiBranchMutation.reset
  }
}