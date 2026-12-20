import { render, screen, fireEvent } from '@testing-library/react'
import { HeatmapControls } from '../heatmap-controls'
import { TopAreasList } from '../top-areas-list'
import { TopArea } from '@/types'

// Mock data
const mockTopAreas: TopArea[] = [
  {
    rank: 1,
    h3_id: "8a1fb46622dffff",
    score: 85,
    confidence: 0.9,
    area_name: "Test Area 1",
    description: "High traffic area with good demographics",
    pop_density: 8000,
    income_proxy: 5000000,
    competitor_count: 3,
    lat: -7.2575,
    lon: 112.7521
  },
  {
    rank: 2,
    h3_id: "8a1fb46622e7fff",
    score: 72,
    confidence: 0.8,
    area_name: "Test Area 2",
    description: "Moderate competition with growth potential",
    pop_density: 6500,
    income_proxy: 4200000,
    competitor_count: 2,
    lat: -7.2892,
    lon: 112.7801
  }
]

describe('Heatmap Components', () => {
  describe('HeatmapControls', () => {
    it('renders category selection', () => {
      render(
        <HeatmapControls
          selectedCategory="coffee_shop"
          onCategoryChange={() => {}}
          opacity={0.7}
          onOpacityChange={() => {}}
          isVisible={true}
          onToggleVisibility={() => {}}
        />
      )
      
      expect(screen.getByText('Pengaturan Heatmap')).toBeInTheDocument()
      expect(screen.getByText('Kategori Bisnis')).toBeInTheDocument()
    })

    it('shows statistics when provided', () => {
      render(
        <HeatmapControls
          selectedCategory="coffee_shop"
          onCategoryChange={() => {}}
          opacity={0.7}
          onOpacityChange={() => {}}
          isVisible={true}
          onToggleVisibility={() => {}}
          totalHexes={1250}
          avgScore={67.5}
        />
      )
      
      expect(screen.getByText('1,250')).toBeInTheDocument()
      expect(screen.getByText('68')).toBeInTheDocument()
    })

    it('shows legend when visible and category selected', () => {
      render(
        <HeatmapControls
          selectedCategory="coffee_shop"
          onCategoryChange={() => {}}
          opacity={0.7}
          onOpacityChange={() => {}}
          isVisible={true}
          onToggleVisibility={() => {}}
        />
      )
      
      expect(screen.getByText('Legenda Skor')).toBeInTheDocument()
      expect(screen.getByText('Sangat Baik')).toBeInTheDocument()
    })
  })

  describe('TopAreasList', () => {
    it('renders loading state', () => {
      render(
        <TopAreasList
          areas={[]}
          isLoading={true}
        />
      )
      
      expect(screen.getByText('Area Terbaik')).toBeInTheDocument()
      // Should show loading skeletons
      expect(document.querySelectorAll('.animate-pulse')).toHaveLength(5)
    })

    it('renders empty state', () => {
      render(
        <TopAreasList
          areas={[]}
          isLoading={false}
        />
      )
      
      expect(screen.getByText('Pilih kategori bisnis untuk melihat area dengan prospek terbaik')).toBeInTheDocument()
    })

    it('renders areas list', () => {
      render(
        <TopAreasList
          areas={mockTopAreas}
          isLoading={false}
        />
      )
      
      expect(screen.getByText('#1 Test Area 1')).toBeInTheDocument()
      expect(screen.getByText('#2 Test Area 2')).toBeInTheDocument()
      expect(screen.getByText('85')).toBeInTheDocument()
      expect(screen.getByText('72')).toBeInTheDocument()
    })

    it('calls onAreaClick when area is clicked', () => {
      const mockOnAreaClick = jest.fn()
      
      render(
        <TopAreasList
          areas={mockTopAreas}
          isLoading={false}
          onAreaClick={mockOnAreaClick}
        />
      )
      
      fireEvent.click(screen.getByText('#1 Test Area 1').closest('div')!)
      expect(mockOnAreaClick).toHaveBeenCalledWith(mockTopAreas[0])
    })

    it('shows first area with special styling', () => {
      render(
        <TopAreasList
          areas={mockTopAreas}
          isLoading={false}
        />
      )
      
      // First area should have star icon
      const firstArea = screen.getByText('#1 Test Area 1').closest('div')
      expect(firstArea).toHaveClass('bg-gradient-to-r', 'from-yellow-50', 'to-orange-50')
    })
  })
})