"use client"

import { useState } from "react"
import { HeatmapControls } from "@/components/maps/heatmap-controls"
import { TopAreasList } from "@/components/maps/top-areas-list"
import { TopArea } from "@/types"

// Mock data for testing
const mockTopAreas: TopArea[] = [
  {
    name: "Tunjungan Plaza Area",
    score: 92,
    description: "Area komersial dengan traffic tinggi dan daya beli masyarakat yang baik",
    lat: -7.2575,
    lon: 112.7521
  },
  {
    name: "Pakuwon Mall Area", 
    score: 88,
    description: "Kawasan bisnis modern dengan akses transportasi yang mudah",
    lat: -7.2892,
    lon: 112.7801
  },
  {
    name: "Surabaya Town Square",
    score: 85,
    description: "Pusat perbelanjaan populer dengan target market yang sesuai",
    lat: -7.2819,
    lon: 112.7956
  },
  {
    name: "Galaxy Mall Area",
    score: 82,
    description: "Area strategis dengan kompetisi yang moderat",
    lat: -7.2456,
    lon: 112.7378
  },
  {
    name: "Ciputra World Area",
    score: 79,
    description: "Lokasi premium dengan potensi pertumbuhan yang baik",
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
    alert(`Clicked on ${area.name} with score ${area.score}`)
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