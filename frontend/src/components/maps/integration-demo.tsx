"use client"

import { useState } from "react"
import { MapContainer } from "./map-container"
import { CategorySelector } from "./category-selector"
import { LocationPin } from "./location-pin"
// import { MapControls } from "./map-controls" // Unused import
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { BusinessCategory } from "@/lib/api"

interface Location {
  id: string
  lat: number
  lon: number
  address?: string
  score?: number
}

export function MapIntegrationDemo() {
  const [selectedLocations, setSelectedLocations] = useState<Location[]>([])
  const [selectedCategory, setSelectedCategory] = useState<BusinessCategory>('coffee_shop')
  const [mapMode, setMapMode] = useState<'single' | 'compare'>('single')

  const handleLocationSelect = (lat: number, lon: number, address?: string) => {
    const newLocation: Location = {
      id: `${lat}-${lon}-${Date.now()}`,
      lat,
      lon,
      address,
      score: Math.floor(Math.random() * 100) // Mock score for demo
    }

    if (mapMode === 'single') {
      setSelectedLocations([newLocation])
    } else if (mapMode === 'compare' && selectedLocations.length < 3) {
      setSelectedLocations(prev => [...prev, newLocation])
    }
  }

  const clearLocations = () => {
    setSelectedLocations([])
  }

  const removeLocation = (locationId: string) => {
    setSelectedLocations(prev => prev.filter(loc => loc.id !== locationId))
  }

  return (
    <div className="w-full h-screen p-4 bg-gray-50">
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4 h-full">
        {/* Map Section */}
        <div className="lg:col-span-3">
          <Card className="h-full">
            <CardHeader>
              <CardTitle>Interactive Map Demo</CardTitle>
              <CardDescription>
                Test all map components working together
              </CardDescription>
            </CardHeader>
            <CardContent className="h-[calc(100%-5rem)]">
              <MapContainer
                onLocationSelect={handleLocationSelect}
                selectedLocations={selectedLocations}
                mode={mapMode}
                className="h-full"
              />
            </CardContent>
          </Card>
        </div>

        {/* Controls Panel */}
        <div className="space-y-4">
          {/* Category Selection */}
          <Card>
            <CardHeader>
              <CardTitle>Business Category</CardTitle>
            </CardHeader>
            <CardContent>
              <CategorySelector
                value={selectedCategory}
                onValueChange={setSelectedCategory}
              />
            </CardContent>
          </Card>

          {/* Mode Selection */}
          <Card>
            <CardHeader>
              <CardTitle>Map Mode</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              <Button
                variant={mapMode === 'single' ? 'default' : 'outline'}
                onClick={() => setMapMode('single')}
                className="w-full"
              >
                Single Location
              </Button>
              <Button
                variant={mapMode === 'compare' ? 'default' : 'outline'}
                onClick={() => setMapMode('compare')}
                className="w-full"
              >
                Compare Locations
              </Button>
            </CardContent>
          </Card>

          {/* Selected Locations */}
          <Card>
            <CardHeader>
              <CardTitle>Selected Locations ({selectedLocations.length})</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              {selectedLocations.length === 0 ? (
                <p className="text-sm text-muted-foreground">
                  Click on the map to select locations
                </p>
              ) : (
                <>
                  {selectedLocations.map((location, index) => (
                    <div key={location.id} className="flex items-center justify-between p-2 bg-muted rounded">
                      <div className="flex items-center space-x-2">
                        <LocationPin
                          variant="numbered"
                          label={(index + 1).toString()}
                          size="sm"
                        />
                        <div>
                          <p className="text-sm font-medium">
                            Location {index + 1}
                          </p>
                          <p className="text-xs text-muted-foreground">
                            {location.lat.toFixed(4)}, {location.lon.toFixed(4)}
                          </p>
                          {location.score && (
                            <p className="text-xs text-primary">
                              Score: {location.score}
                            </p>
                          )}
                        </div>
                      </div>
                      <Button
                        size="sm"
                        variant="ghost"
                        onClick={() => removeLocation(location.id)}
                      >
                        ×
                      </Button>
                    </div>
                  ))}
                  <Button
                    variant="outline"
                    onClick={clearLocations}
                    className="w-full"
                  >
                    Clear All
                  </Button>
                </>
              )}
            </CardContent>
          </Card>

          {/* Pin Variants Demo */}
          <Card>
            <CardHeader>
              <CardTitle>Pin Variants</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-center space-x-2">
                <LocationPin variant="default" />
                <span className="text-sm">Default Pin</span>
              </div>
              <div className="flex items-center space-x-2">
                <LocationPin variant="numbered" label="1" />
                <span className="text-sm">Numbered Pin</span>
              </div>
              <div className="flex items-center space-x-2">
                <LocationPin variant="scored" score={85} showScore={false} />
                <span className="text-sm">High Score (85)</span>
              </div>
              <div className="flex items-center space-x-2">
                <LocationPin variant="scored" score={45} showScore={false} />
                <span className="text-sm">Medium Score (45)</span>
              </div>
              <div className="flex items-center space-x-2">
                <LocationPin variant="scored" score={25} showScore={false} />
                <span className="text-sm">Low Score (25)</span>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}