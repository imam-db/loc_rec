/**
 * Tests for useLocationScore hook
 */
import { renderHook, waitFor } from '@testing-library/react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { ReactNode } from 'react'
import { useLocationScore } from '@/hooks/use-location-score'

// Mock the API client
jest.mock('@/lib/api-client', () => ({
  getLocationScore: jest.fn(),
}))

const mockGetLocationScore = require('@/lib/api-client').getLocationScore as jest.MockedFunction<any>

const mockLocationScore = {
  score: 85,
  h3_id: '882a100855fffff',
  factors: [
    {
      name: 'Population Density',
      value: '12,000 people/km²',
      score: 80,
      description: 'Good population density',
      impact: 'positive'
    }
  ],
  recommendation: 'Good location for coffee shop',
  confidence: 0.85
}

const createWrapper = () => {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false }
    }
  })
  
  return ({ children }: { children: ReactNode }) => (
    <QueryClientProvider client={queryClient}>
      {children}
    </QueryClientProvider>
  )
}

describe('useLocationScore', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('returns loading state initially', () => {
    mockGetLocationScore.mockImplementation(() => new Promise(() => {})) // Never resolves
    
    const { result } = renderHook(
      () => useLocationScore({ lat: -7.2575, lon: 112.7521, category: 'coffee_shop' }),
      { wrapper: createWrapper() }
    )

    expect(result.current.isLoading).toBe(true)
    expect(result.current.data).toBeUndefined()
    expect(result.current.error).toBeNull()
  })

  it('fetches and returns location score data', async () => {
    mockGetLocationScore.mockResolvedValue(mockLocationScore)
    
    const { result } = renderHook(
      () => useLocationScore({ lat: -7.2575, lon: 112.7521, category: 'coffee_shop' }),
      { wrapper: createWrapper() }
    )

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false)
    })

    expect(result.current.data).toEqual(mockLocationScore)
    expect(result.current.error).toBeNull()
    expect(mockGetLocationScore).toHaveBeenCalledWith(-7.2575, 112.7521, 'coffee_shop')
  })

  it('handles API errors', async () => {
    const errorMessage = 'Location data not available'
    mockGetLocationScore.mockRejectedValue(new Error(errorMessage))
    
    const { result } = renderHook(
      () => useLocationScore({ lat: -7.2575, lon: 112.7521, category: 'coffee_shop' }),
      { wrapper: createWrapper() }
    )

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false)
    })

    expect(result.current.data).toBeUndefined()
    expect(result.current.error).toBeTruthy()
  })

  it('does not fetch when coordinates are invalid', () => {
    const { result } = renderHook(
      () => useLocationScore({ lat: 91, lon: 181, category: 'coffee_shop' }),
      { wrapper: createWrapper() }
    )

    expect(result.current.isLoading).toBe(false)
    expect(result.current.data).toBeUndefined()
    expect(mockGetLocationScore).not.toHaveBeenCalled()
  })

  it('does not fetch when category is invalid', () => {
    const { result } = renderHook(
      () => useLocationScore({ lat: -7.2575, lon: 112.7521, category: 'invalid_category' }),
      { wrapper: createWrapper() }
    )

    expect(result.current.isLoading).toBe(false)
    expect(result.current.data).toBeUndefined()
    expect(mockGetLocationScore).not.toHaveBeenCalled()
  })

  it('caches results for same parameters', async () => {
    mockGetLocationScore.mockResolvedValue(mockLocationScore)
    
    const { result: result1 } = renderHook(
      () => useLocationScore({ lat: -7.2575, lon: 112.7521, category: 'coffee_shop' }),
      { wrapper: createWrapper() }
    )

    await waitFor(() => {
      expect(result1.current.isLoading).toBe(false)
    })

    const { result: result2 } = renderHook(
      () => useLocationScore({ lat: -7.2575, lon: 112.7521, category: 'coffee_shop' }),
      { wrapper: createWrapper() }
    )

    expect(result2.current.data).toEqual(mockLocationScore)
    expect(mockGetLocationScore).toHaveBeenCalledTimes(1) // Should use cache
  })

  it('refetches when parameters change', async () => {
    mockGetLocationScore.mockResolvedValue(mockLocationScore)
    
    const { result, rerender } = renderHook(
      ({ lat, lon, category }) => useLocationScore({ lat, lon, category }),
      { 
        wrapper: createWrapper(),
        initialProps: { lat: -7.2575, lon: 112.7521, category: 'coffee_shop' }
      }
    )

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false)
    })

    // Change category
    rerender({ lat: -7.2575, lon: 112.7521, category: 'restaurant' })

    expect(mockGetLocationScore).toHaveBeenCalledWith(-7.2575, 112.7521, 'restaurant')
  })

  it('provides retry functionality', async () => {
    mockGetLocationScore.mockRejectedValueOnce(new Error('Network error'))
      .mockResolvedValueOnce(mockLocationScore)
    
    const { result } = renderHook(
      () => useLocationScore({ lat: -7.2575, lon: 112.7521, category: 'coffee_shop' }),
      { wrapper: createWrapper() }
    )

    await waitFor(() => {
      expect(result.current.error).toBeTruthy()
    })

    // Retry
    result.current.refetch()

    await waitFor(() => {
      expect(result.current.data).toEqual(mockLocationScore)
    })
  })

  it('handles quota exceeded errors', async () => {
    const quotaError = new Error('API quota exceeded')
    quotaError.name = 'QuotaExceededError'
    mockGetLocationScore.mockRejectedValue(quotaError)
    
    const { result } = renderHook(
      () => useLocationScore({ lat: -7.2575, lon: 112.7521, category: 'coffee_shop' }),
      { wrapper: createWrapper() }
    )

    await waitFor(() => {
      expect(result.current.error).toBeTruthy()
    })

    expect(result.current.error?.message).toContain('quota exceeded')
  })

  it('handles network errors gracefully', async () => {
    const networkError = new Error('Network request failed')
    networkError.name = 'NetworkError'
    mockGetLocationScore.mockRejectedValue(networkError)
    
    const { result } = renderHook(
      () => useLocationScore({ lat: -7.2575, lon: 112.7521, category: 'coffee_shop' }),
      { wrapper: createWrapper() }
    )

    await waitFor(() => {
      expect(result.current.error).toBeTruthy()
    })

    expect(result.current.error?.message).toContain('Network request failed')
  })
})
