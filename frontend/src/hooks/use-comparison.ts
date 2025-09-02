import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { ApiClient } from '@/lib/api-client'
import { LocationInput, ComparisonResponse } from '@/types'

export function useComparison() {
  const [selectedLocations, setSelectedLocations] = useState<LocationInput[]>([])

  const comparisonMutation = useMutation({
    mutationFn: ({ locations, category }: { locations: LocationInput[], category: string }) =>
      ApiClient.compareLocations(locations, category),
    onError: (error) => {
      console.error('Comparison error:', error)
    }
  })

  const addLocation = (location: LocationInput) => {
    if (selectedLocations.length >= 3) {
      throw new Error('Maximum 3 locations allowed for comparison')
    }
    
    // Check if location already exists
    const exists = selectedLocations.some(loc => 
      Math.abs(loc.lat - location.lat) < 0.0001 && 
      Math.abs(loc.lon - location.lon) < 0.0001
    )
    
    if (exists) {
      throw new Error('Location already selected')
    }

    setSelectedLocations(prev => [...prev, location])
  }

  const removeLocation = (index: number) => {
    setSelectedLocations(prev => prev.filter((_, i) => i !== index))
  }

  const updateLocation = (index: number, updates: Partial<LocationInput>) => {
    setSelectedLocations(prev => 
      prev.map((loc, i) => i === index ? { ...loc, ...updates } : loc)
    )
  }

  const clearLocations = () => {
    setSelectedLocations([])
  }

  const compareLocations = (category: string) => {
    if (selectedLocations.length < 2) {
      throw new Error('At least 2 locations required for comparison')
    }
    
    return comparisonMutation.mutate({ locations: selectedLocations, category })
  }

  return {
    selectedLocations,
    addLocation,
    removeLocation,
    updateLocation,
    clearLocations,
    compareLocations,
    isComparing: comparisonMutation.isPending,
    comparisonResult: comparisonMutation.data,
    comparisonError: comparisonMutation.error,
    resetComparison: comparisonMutation.reset
  }
}