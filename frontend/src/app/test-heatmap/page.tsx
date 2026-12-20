"use client"

import { useState } from "react"
import { HeatmapControls } from "@/components/maps/heatmap-controls"
import { TopAreasList } from "@/components/maps/top-areas-list"
import { TopArea } from "@/types"

// Mock data for testing
const mockTopAreas: TopArea[] = [
  {
    rank: 1,
    h3_id: "8a1fb46622dffff",
    score: 92,
    confidence: 0.95,
    area_name: "Tunjungan Plaza Area",
    description: "Area komersial dengan traffic tinggi dan daya beli masyarakat yang baik",
    pop_density: 12000,
    income_proxy: 8000000,
    competitor_count: 5,
    lat: -7.2575,
    lon: 112.7521
  },
  {
    rank: 2,
    h3_id: "8a1fb46622e7fff",
    score: 88,
    confidence: 0.92,
    area_name: "Pakuwon Mall Area",
    description: "Kawasan bisnis modern dengan akses transportasi yang mudah",
    pop_density: 10500,
    income_proxy: 7200000,
    competitor_count: 4,
    lat: -7.2892,
    lon: 112.7801
  },
  {
    rank: 3,
    h3_id: "8a1fb46622effff",
    score: 85,
    confidence: 0.88,
    area_name: "Surabaya Town Square",
    description: "Pusat perbelanjaan populer dengan target market yang sesuai",
    pop_density: 9800,
    income_proxy: 6500000,
    competitor_count: 3,
    lat: -7.2819,
    lon: 112.7956
  },
  {
    rank: 4,
    h3_id: "8a1fb46622f7fff",
    score: 82,
    confidence: 0.85,
    area_name: "Galaxy Mall Area",
    description: "Area strategis dengan kompetisi yang moderat",
    pop_density: 8500,
    income_proxy: 5800000,
    competitor_count: 2,
    lat: -7.2456,
    lon: 112.7378
  },
  {
    rank: 5,
    h3_id: "8a1fb46623dffff",
    score: 79,
    confidence: 0.82,
    area_name: "Ciputra World Area",
    description: "Lokasi premium dengan potensi pertumbuhan yang baik",
    pop_density: 7800,
    income_proxy: 5200000,
    competitor_count: 2,
    lat: -7.2711,
    lon: 112.7234
  }
]

export default function TestHeatmapPage() {
  const [selectedCategory, setSelectedCategory] = useState<string>('coffee_shop')
  const [opacity, setOpacity] = useState<number>(0.7)
  const [isVisible, setIsVisible] = useState<boolean>(true)
  const [isLoading, setIsLoading] = useState<boolean>(false)

  const handleAreaClick = (area: TopArea) => {
    console.log('Area clicked:', area)
    alert(`Clicked on ${area.area_name} with score ${area.score}`)
  }

  const handleRefresh = () => {
    setIsLoading(true)
    setTimeout(() => setIsLoading(false), 2000)
  }

  return (
    <div className="container mx-auto p-4">
      <h1 className="text-2xl font-bold mb-6">Test Heatmap Components</h1>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Heatmap Controls */}
        <div>
          <h2 className="text-lg font-semibold mb-4">Heatmap Controls</h2>
          <HeatmapControls
            selectedCategory={selectedCategory}
            onCategoryChange={setSelectedCategory}
            opacity={opacity}
            onOpacityChange={setOpacity}
            isVisible={isVisible}
            onToggleVisibility={setIsVisible}
            isLoading={isLoading}
            onRefresh={handleRefresh}
            totalHexes={1250}
            avgScore={67.5}
          />
        </div>

        {/* Top Areas List */}
        <div>
          <h2 className="text-lg font-semibold mb-4">Top Areas List</h2>
          <TopAreasList
            areas={mockTopAreas}
            isLoading={isLoading}
            onAreaClick={handleAreaClick}
          />
        </div>
      </div>

      {/* Current State Display */}
      <div className="mt-8 p-4 bg-gray-100 rounded-lg">
        <h3 className="font-semibold mb-2">Current State:</h3>
        <ul className="text-sm space-y-1">
          <li><strong>Category:</strong> {selectedCategory}</li>
          <li><strong>Opacity:</strong> {Math.round(opacity * 100)}%</li>
          <li><strong>Visible:</strong> {isVisible ? 'Yes' : 'No'}</li>
          <li><strong>Loading:</strong> {isLoading ? 'Yes' : 'No'}</li>
        </ul>
      </div>
    </div>
  )
}