"use client"

import { MainLayout } from "@/components/layout/main-layout"
import { MapContainer } from "@/components/maps/map-container"
import { CategorySelector } from "@/components/maps/category-selector"
import { LocationAnalysis } from "@/components/features/location-analysis/location-analysis"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { useLocationStore } from "@/stores/location-store"
import { useLocationScore } from "@/hooks/use-location-score"
import { BusinessCategory } from "@/types"
import { MapPin, Target } from "lucide-react"

export default function AnalysisPage() {
  const {
    currentLocation,
    selectedCategory,
    setCurrentLocation,
    setSelectedCategory
  } = useLocationStore()

  const {
    data: locationScore,
    isLoading,
    error,
    refetch
  } = useLocationScore(
    currentLocation?.lat,
    currentLocation?.lon,
    selectedCategory as BusinessCategory,
    { enabled: false } // Don't auto-fetch, wait for manual trigger
  )

  const handleLocationSelect = (lat: number, lon: number, address?: string) => {
    setCurrentLocation({
      id: `${lat}-${lon}`,
      lat,
      lon,
      address: address || `${lat.toFixed(6)}, ${lon.toFixed(6)}`
    })
  }

  const handleAnalyze = () => {
    if (!currentLocation || !selectedCategory) return
    refetch()
  }

  return (
    <MainLayout showFooter={false}>
      <div className="container mx-auto p-4 h-[calc(100vh-3.5rem)]">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 h-full">
          {/* Map Section */}
          <div className="lg:col-span-2 h-full">
            <Card className="h-full">
              <CardHeader>
                <CardTitle>Pilih Lokasi untuk Dianalisis</CardTitle>
                <CardDescription>
                  Klik pada peta untuk memilih lokasi yang ingin Anda analisis
                </CardDescription>
              </CardHeader>
              <CardContent className="h-[calc(100%-5rem)]">
                <MapContainer
                  onLocationSelect={handleLocationSelect}
                  selectedLocations={currentLocation ? [currentLocation] : []}
                  mode="single"
                  className="h-full"
                />
              </CardContent>
            </Card>
          </div>

          {/* Analysis Panel */}
          <div className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Pengaturan Analisis</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium flex items-center space-x-2">
                    <Target className="h-4 w-4" />
                    <span>Kategori Bisnis</span>
                  </label>
                  <CategorySelector
                    value={selectedCategory as any}
                    onValueChange={setSelectedCategory as any}
                  />
                </div>

                {currentLocation && (
                  <div className="space-y-2">
                    <label className="text-sm font-medium flex items-center space-x-2">
                      <MapPin className="h-4 w-4" />
                      <span>Lokasi Terpilih</span>
                    </label>
                    <div className="p-3 bg-muted rounded-md space-y-1">
                      {currentLocation.address && (
                        <p className="text-sm font-medium">
                          {currentLocation.address.split(',')[0]}
                        </p>
                      )}
                      <p className="text-xs text-muted-foreground">
                        {currentLocation.lat.toFixed(6)}, {currentLocation.lon.toFixed(6)}
                      </p>
                    </div>
                  </div>
                )}

                <Button
                  onClick={handleAnalyze}
                  disabled={!currentLocation || !selectedCategory || isLoading}
                  className="w-full"
                >
                  {isLoading ? "Menganalisis..." : "Analisis Lokasi"}
                </Button>
              </CardContent>
            </Card>

            {/* Location Analysis Results */}
            <div className="space-y-4">
              <LocationAnalysis
                score={locationScore}
                loading={isLoading}
                error={error?.message}
                onRetry={refetch}
              />
            </div>
          </div>
        </div>
      </div>
    </MainLayout>
  )
}