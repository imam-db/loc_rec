"use client"

import { useState, useCallback } from "react"
import { MainLayout } from "@/components/layout/main-layout"
import { MapContainer } from "@/components/maps/map-container"
import { HeatmapControls } from "@/components/maps/heatmap-controls"
import { TopAreasList } from "@/components/maps/top-areas-list"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { useHeatmap } from "@/hooks/use-heatmap"
import { HeatmapData, TopArea } from "@/types"

export default function HeatmapPage() {
  const [selectedCategory, setSelectedCategory] = useState<string>('')
  const [hoveredHex, setHoveredHex] = useState<HeatmapData | null>(null)
  const [flyToLocation, setFlyToLocation] = useState<{ lat: number; lon: number; zoom?: number } | null>(null)

  const {
    data: heatmapData,
    topAreas,
    metadata,
    isLoading,
    error,
    refetch,
    opacity,
    setOpacity,
    isVisible,
    setIsVisible,
  } = useHeatmap({
    city: 'surabaya',
    category: selectedCategory,
    enabled: !!selectedCategory,
  })

  const handleAreaClick = useCallback((area: TopArea) => {
    // Fly to the selected area
    setFlyToLocation({
      lat: area.lat,
      lon: area.lon,
      zoom: 16
    })
  }, [])

  const handleHeatmapHover = useCallback((hexData: HeatmapData | null) => {
    setHoveredHex(hexData)
  }, [])

  return (
    <MainLayout showFooter={false}>
      <div className="container mx-auto p-4 h-[calc(100vh-3.5rem)]">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-4 h-full">
          {/* Map Section */}
          <div className="lg:col-span-3 h-full">
            <Card className="h-full">
              <CardHeader>
                <CardTitle>Peta Peluang Bisnis</CardTitle>
                <CardDescription>
                  Visualisasi area dengan potensi terbaik untuk kategori bisnis yang dipilih
                </CardDescription>
              </CardHeader>
              <CardContent className="h-[calc(100%-5rem)]">
                <MapContainer
                  mode="heatmap"
                  heatmapData={heatmapData}
                  heatmapCategory={selectedCategory}
                  heatmapOpacity={opacity}
                  heatmapVisible={isVisible}
                  onHeatmapHover={handleHeatmapHover}
                  flyToLocation={flyToLocation}
                  className="h-full"
                />
              </CardContent>
            </Card>
          </div>

          {/* Controls Panel */}
          <div className="space-y-4">
            {/* Heatmap Controls */}
            <HeatmapControls
              selectedCategory={selectedCategory}
              onCategoryChange={setSelectedCategory}
              opacity={opacity}
              onOpacityChange={setOpacity}
              isVisible={isVisible}
              onToggleVisibility={setIsVisible}
              isLoading={isLoading}
              onRefresh={refetch}
              totalHexes={metadata?.totalHexes}
              avgScore={metadata?.avgScore}
            />

            {/* Top Areas List */}
            <TopAreasList
              areas={topAreas}
              isLoading={isLoading && !!selectedCategory}
              onAreaClick={handleAreaClick}
            />

            {/* Error Display */}
            {error && (
              <Card>
                <CardContent className="pt-6">
                  <div className="text-center text-red-600">
                    <p className="text-sm">Gagal memuat data heatmap</p>
                    <p className="text-xs text-muted-foreground mt-1">
                      {error.message}
                    </p>
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Hovered Hex Info */}
            {hoveredHex && (
              <Card>
                <CardHeader>
                  <CardTitle className="text-sm">Area yang Dipilih</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span>Skor:</span>
                      <span className="font-bold">{Math.round(hoveredHex.score)}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>H3 ID:</span>
                      <span className="text-xs font-mono">{hoveredHex.h3_id}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Koordinat:</span>
                      <span className="text-xs">
                        {hoveredHex.lat.toFixed(4)}, {hoveredHex.lon.toFixed(4)}
                      </span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )}
          </div>
        </div>
      </div>
    </MainLayout>
  )
}