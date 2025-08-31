import { create } from 'zustand'
import { devtools } from 'zustand/middleware'

export interface Location {
  id: string
  lat: number
  lon: number
  address?: string
}

export interface LocationScore {
  score: number
  h3_id: string
  factors: Array<{
    name: string
    value: string
    score: number
    description: string
    impact: 'positive' | 'negative' | 'neutral'
  }>
  recommendation: string
  confidence: number
}

export interface LocationState {
  // Selected locations
  selectedLocations: Location[]
  currentLocation: Location | null
  
  // Analysis results
  currentScore: LocationScore | null
  comparisonResults: Array<{
    location: Location
    score: LocationScore
  }>
  
  // UI state
  isAnalyzing: boolean
  selectedCategory: string
  mapMode: 'single' | 'heatmap' | 'compare' | 'multi-branch'
  
  // Actions
  setCurrentLocation: (location: Location | null) => void
  addSelectedLocation: (location: Location) => void
  removeSelectedLocation: (locationId: string) => void
  clearSelectedLocations: () => void
  setCurrentScore: (score: LocationScore | null) => void
  setComparisonResults: (results: Array<{ location: Location; score: LocationScore }>) => void
  setIsAnalyzing: (isAnalyzing: boolean) => void
  setSelectedCategory: (category: string) => void
  setMapMode: (mode: 'single' | 'heatmap' | 'compare' | 'multi-branch') => void
}

export const useLocationStore = create<LocationState>()(
  devtools(
    (set) => ({
      // Initial state
      selectedLocations: [],
      currentLocation: null,
      currentScore: null,
      comparisonResults: [],
      isAnalyzing: false,
      selectedCategory: 'coffee_shop',
      mapMode: 'single',

      // Actions
      setCurrentLocation: (location) =>
        set({ currentLocation: location }, false, 'setCurrentLocation'),

      addSelectedLocation: (location) =>
        set(
          (state) => ({
            selectedLocations: [...state.selectedLocations, location]
          }),
          false,
          'addSelectedLocation'
        ),

      removeSelectedLocation: (locationId) =>
        set(
          (state) => ({
            selectedLocations: state.selectedLocations.filter(
              (loc) => loc.id !== locationId
            )
          }),
          false,
          'removeSelectedLocation'
        ),

      clearSelectedLocations: () =>
        set({ selectedLocations: [] }, false, 'clearSelectedLocations'),

      setCurrentScore: (score) =>
        set({ currentScore: score }, false, 'setCurrentScore'),

      setComparisonResults: (results) =>
        set({ comparisonResults: results }, false, 'setComparisonResults'),

      setIsAnalyzing: (isAnalyzing) =>
        set({ isAnalyzing }, false, 'setIsAnalyzing'),

      setSelectedCategory: (category) =>
        set({ selectedCategory: category }, false, 'setSelectedCategory'),

      setMapMode: (mode) =>
        set({ mapMode: mode }, false, 'setMapMode'),
    }),
    {
      name: 'location-store',
    }
  )
)