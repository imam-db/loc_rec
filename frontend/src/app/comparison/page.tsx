'use client'

import React, { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Badge } from '@/components/ui/badge'
import { MapContainer } from '@/components/maps/map-container'
import { LocationSelector } from '@/components/features/comparison/location-selector'
import { ComparisonTable } from '@/components/features/comparison/comparison-table'
import { ExportResults } from '@/components/features/export/export-results'
import { useComparison } from '@/hooks/use-comparison'
import { useToast } from '@/hooks/use-toast'
import { Location, LocationInput } from '@/types'
import { BUSINESS_CATEGORIES } from '@/lib/api'
import { 
  GitCompare, 
  MapPin, 
  AlertCircle,
  CheckCircle2,
  Zap
} from 'lucide-react'

export default function ComparisonPage() {
  const [selectedCategory, setSelectedCategory] = useState('coffee_shop')
  const { toast } = useToast()
  
  const {
    selectedLocations,
    addLocation,
    removeLocation,
    updateLocation,
    compareLocations,
    isComparing,
    comparisonResult,
    comparisonError,
    resetComparison
  } = useComparison()

  const handleMapClick = (lat: number, lon: number) => {
    try {
      const newLocation: LocationInput = {
        lat,
        lon,
        name: `Lokasi ${selectedLocations.length + 1}`
      }
      addLocation(newLocation)
      
      toast({
        title: "Lokasi ditambahkan",
        description: `Lokasi baru telah ditambahkan untuk perbandingan`,
      })
    } catch (error: any) {
      toast({
        title: "Gagal menambah lokasi",
        description: error.message,
        variant: "destructive"
      })
    }
  }

  const handleLocationAdd = (location: Location) => {
    try {
      const locationInput: LocationInput = {
        lat: location.lat,
        lon: location.lon,
        name: location.address
      }
      addLocation(locationInput)
      
      toast({
        title: "Lokasi ditambahkan",
        description: `Lokasi telah ditambahkan untuk perbandingan`,
      })
    } catch (error: any) {
      toast({
        title: "Gagal menambah lokasi",
        description: error.message,
        variant: "destructive"
      })
    }
  }

  const handleLocationRemove = (locationId: string) => {
    const index = selectedLocations.findIndex((_, i) => i.toString() === locationId)
    if (index !== -1) {
      removeLocation(index)
      toast({
        title: "Lokasi dihapus",
        description: "Lokasi telah dihapus dari perbandingan",
      })
    }
  }

  const handleLocationUpdate = (locationId: string, updates: Partial<Location>) => {
    const index = selectedLocations.findIndex((_, i) => i.toString() === locationId)
    if (index !== -1) {
      updateLocation(index, updates)
    }
  }

  const handleCompare = () => {
    try {
      compareLocations(selectedCategory)
    } catch (error: any) {
      toast({
        title: "Gagal membandingkan lokasi",
        description: error.message,
        variant: "destructive"
      })
    }
  }

  const canCompare = selectedLocations.length >= 2 && !isComparing

  // Convert selected locations to map format
  const mapLocations = selectedLocations.map((loc, index) => ({
    id: index.toString(),
    lat: loc.lat,
    lon: loc.lon,
    address: loc.name || `Lokasi ${index + 1}`
  }))

  return (
    <div className="container mx-auto px-4 py-6 space-y-6">
      {/* Header */}
      <div className="text-center space-y-2">
        <h1 className="text-3xl font-bold flex items-center justify-center gap-2">
          <GitCompare className="h-8 w-8" />
          Perbandingan Lokasi
        </h1>
        <p className="text-gray-600 max-w-2xl mx-auto">
          Bandingkan hingga 3 lokasi secara bersamaan untuk menemukan lokasi terbaik 
          untuk usaha Anda berdasarkan analisis komprehensif.
        </p>
      </div>

      {/* Category Selection */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Pengaturan Analisis</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <label className="text-sm font-medium">Kategori Usaha</label>
              <Select 
                value={selectedCategory} 
                onValueChange={setSelectedCategory}
                disabled={isComparing}
              >
                <SelectTrigger>
                  <SelectValue />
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

            <div className="flex items-end">
              <Button
                onClick={handleCompare}
                disabled={!canCompare}
                size="lg"
                className="w-full"
              >
                {isComparing ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                    Menganalisis...
                  </>
                ) : (
                  <>
                    <Zap className="h-4 w-4 mr-2" />
                    Bandingkan Lokasi ({selectedLocations.length})
                  </>
                )}
              </Button>
            </div>
          </div>

          {!canCompare && selectedLocations.length < 2 && (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3">
              <div className="flex items-center gap-2 text-yellow-800">
                <AlertCircle className="h-4 w-4" />
                <span className="text-sm">
                  Pilih minimal 2 lokasi untuk memulai perbandingan
                </span>
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Map */}
        <div className="lg:col-span-2 space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <span className="flex items-center gap-2">
                  <MapPin className="h-5 w-5" />
                  Peta Lokasi
                </span>
                <Badge variant="outline">
                  Klik pada peta untuk menambah lokasi
                </Badge>
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              <div className="h-96 rounded-lg overflow-hidden">
                <MapContainer
                  onLocationSelect={handleMapClick}
                  selectedLocations={mapLocations}
                  mode="compare"
                />
              </div>
            </CardContent>
          </Card>

          {/* Comparison Results */}
          {comparisonResult && (
            <ComparisonTable
              comparisons={comparisonResult.locations}
              onLocationRemove={handleLocationRemove}
              bestLocationId={comparisonResult.best_location?.lat?.toString()}
            />
          )}
        </div>

        {/* Sidebar */}
        <div className="space-y-4">
          {/* Location Selector */}
          <LocationSelector
            selectedLocations={mapLocations}
            onLocationAdd={handleLocationAdd}
            onLocationRemove={handleLocationRemove}
            onLocationUpdate={handleLocationUpdate}
            maxLocations={3}
            isAnalyzing={isComparing}
          />

          {/* Export Results */}
          {comparisonResult && (
            <ExportResults
              data={{
                type: 'comparison',
                comparisons: comparisonResult.locations,
                summary: comparisonResult.summary
              }}
              title="Perbandingan Lokasi"
            />
          )}

          {/* Error Display */}
          {comparisonError && (
            <Card className="border-red-200 bg-red-50">
              <CardContent className="p-4">
                <div className="flex items-center gap-2 text-red-800">
                  <AlertCircle className="h-4 w-4" />
                  <span className="text-sm font-medium">Error</span>
                </div>
                <p className="text-sm text-red-700 mt-1">
                  {comparisonError.message}
                </p>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => resetComparison()}
                  className="mt-2"
                >
                  Coba Lagi
                </Button>
              </CardContent>
            </Card>
          )}

          {/* Success Message */}
          {comparisonResult && (
            <Card className="border-green-200 bg-green-50">
              <CardContent className="p-4">
                <div className="flex items-center gap-2 text-green-800">
                  <CheckCircle2 className="h-4 w-4" />
                  <span className="text-sm font-medium">Analisis Selesai</span>
                </div>
                <p className="text-sm text-green-700 mt-1">
                  {comparisonResult.summary}
                </p>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  )
}