"use client"

import { MainLayout } from "@/components/layout/main-layout"
import { MapContainer } from "@/components/maps/map-container"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Button } from "@/components/ui/button"
import { useLocationStore } from "@/stores/location-store"
import { BUSINESS_CATEGORIES } from "@/lib/api"

export default function AnalysisPage() {
  const {
    currentLocation,
    selectedCategory,
    isAnalyzing,
    setCurrentLocation,
    setSelectedCategory,
    setIsAnalyzing
  } = useLocationStore()

  const handleLocationSelect = (lat: number, lon: number) => {
    setCurrentLocation({
      id: `${lat}-${lon}`,
      lat,
      lon,
      address: `${lat.toFixed(6)}, ${lon.toFixed(6)}`
    })
  }

  const handleAnalyze = () => {
    if (!currentLocation) return
    setIsAnalyzing(true)
    // Analysis logic will be implemented in later tasks
    setTimeout(() => setIsAnalyzing(false), 2000)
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
                  <label className="text-sm font-medium">Kategori Bisnis</label>
                  <Select value={selectedCategory} onValueChange={setSelectedCategory}>
                    <SelectTrigger>
                      <SelectValue placeholder="Pilih kategori bisnis" />
                    </SelectTrigger>
                    <SelectContent>
                      {BUSINESS_CATEGORIES.map((category) => (
                        <SelectItem key={category.value} value={category.value}>
                          {category.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                {currentLocation && (
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Lokasi Terpilih</label>
                    <div className="p-3 bg-muted rounded-md">
                      <p className="text-sm">
                        Lat: {currentLocation.lat.toFixed(6)}
                      </p>
                      <p className="text-sm">
                        Lon: {currentLocation.lon.toFixed(6)}
                      </p>
                    </div>
                  </div>
                )}

                <Button
                  onClick={handleAnalyze}
                  disabled={!currentLocation || isAnalyzing}
                  className="w-full"
                >
                  {isAnalyzing ? "Menganalisis..." : "Analisis Lokasi"}
                </Button>
              </CardContent>
            </Card>

            {/* Results will be shown here in later tasks */}
            <Card>
              <CardHeader>
                <CardTitle>Hasil Analisis</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-muted-foreground">
                  Pilih lokasi dan klik &quot;Analisis Lokasi&quot; untuk melihat hasil
                </p>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </MainLayout>
  )
}