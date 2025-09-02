'use client'

import React, { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { 
  MapPin, 
  Plus, 
  Trash2, 
  Navigation, 
  Search,
  AlertCircle,
  CheckCircle2
} from 'lucide-react'
import { Location } from '@/types'

interface LocationSelectorProps {
  selectedLocations: Location[]
  onLocationAdd: (location: Location) => void
  onLocationRemove: (locationId: string) => void
  onLocationUpdate: (locationId: string, updates: Partial<Location>) => void
  maxLocations?: number
  isAnalyzing?: boolean
}

export function LocationSelector({
  selectedLocations,
  onLocationAdd,
  onLocationRemove,
  onLocationUpdate,
  maxLocations = 3,
  isAnalyzing = false
}: LocationSelectorProps) {
  const [newLocationName, setNewLocationName] = useState('')
  const [newLocationLat, setNewLocationLat] = useState('')
  const [newLocationLon, setNewLocationLon] = useState('')
  const [isAddingManually, setIsAddingManually] = useState(false)

  const canAddMore = selectedLocations.length < maxLocations

  const handleManualAdd = () => {
    const lat = parseFloat(newLocationLat)
    const lon = parseFloat(newLocationLon)

    if (isNaN(lat) || isNaN(lon)) {
      alert('Koordinat tidak valid')
      return
    }

    if (lat < -90 || lat > 90 || lon < -180 || lon > 180) {
      alert('Koordinat di luar jangkauan yang valid')
      return
    }

    const newLocation: Location = {
      id: `manual-${Date.now()}`,
      lat,
      lon,
      address: newLocationName || `Lokasi Manual (${lat.toFixed(4)}, ${lon.toFixed(4)})`
    }

    onLocationAdd(newLocation)
    
    // Reset form
    setNewLocationName('')
    setNewLocationLat('')
    setNewLocationLon('')
    setIsAddingManually(false)
  }

  const handleGetCurrentLocation = () => {
    if (!navigator.geolocation) {
      alert('Geolocation tidak didukung oleh browser ini')
      return
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        const { latitude, longitude } = position.coords
        const currentLocation: Location = {
          id: `current-${Date.now()}`,
          lat: latitude,
          lon: longitude,
          address: `Lokasi Saat Ini (${latitude.toFixed(4)}, ${longitude.toFixed(4)})`
        }
        onLocationAdd(currentLocation)
      },
      (error) => {
        console.error('Error getting location:', error)
        alert('Gagal mendapatkan lokasi saat ini. Pastikan izin lokasi telah diberikan.')
      },
      {
        enableHighAccuracy: true,
        timeout: 10000,
        maximumAge: 300000 // 5 minutes
      }
    )
  }

  const handleLocationNameUpdate = (locationId: string, newName: string) => {
    onLocationUpdate(locationId, { address: newName })
  }

  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <span className="flex items-center gap-2">
            <MapPin className="h-5 w-5" />
            Lokasi untuk Perbandingan
          </span>
          <Badge variant="outline">
            {selectedLocations.length}/{maxLocations}
          </Badge>
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Instructions */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
          <div className="flex items-start gap-2">
            <AlertCircle className="h-4 w-4 text-blue-600 mt-0.5" />
            <div className="text-sm text-blue-800">
              <p className="font-medium mb-1">Cara menambah lokasi:</p>
              <ul className="space-y-1 text-xs">
                <li>• Klik pada peta untuk memilih lokasi</li>
                <li>• Gunakan lokasi saat ini</li>
                <li>• Input koordinat manual</li>
              </ul>
            </div>
          </div>
        </div>

        {/* Selected Locations List */}
        {selectedLocations.length > 0 && (
          <div className="space-y-3">
            <h4 className="font-medium text-sm">Lokasi Terpilih:</h4>
            {selectedLocations.map((location, index) => (
              <div 
                key={location.id}
                className="flex items-center gap-3 p-3 border rounded-lg bg-gray-50"
              >
                <div className="flex-shrink-0">
                  <div className="w-8 h-8 bg-blue-500 text-white rounded-full flex items-center justify-center text-sm font-medium">
                    {index + 1}
                  </div>
                </div>
                
                <div className="flex-1 min-w-0">
                  <Input
                    value={location.address || ''}
                    onChange={(e) => handleLocationNameUpdate(location.id, e.target.value)}
                    placeholder={`Nama lokasi ${index + 1}`}
                    className="text-sm"
                    disabled={isAnalyzing}
                  />
                  <div className="text-xs text-gray-500 mt-1">
                    {location.lat.toFixed(4)}, {location.lon.toFixed(4)}
                  </div>
                </div>
                
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => onLocationRemove(location.id)}
                  disabled={isAnalyzing}
                  className="flex-shrink-0"
                >
                  <Trash2 className="h-4 w-4" />
                </Button>
              </div>
            ))}
          </div>
        )}

        {/* Add Location Options */}
        {canAddMore && !isAnalyzing && (
          <div className="space-y-3">
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="sm"
                onClick={handleGetCurrentLocation}
                className="flex-1"
              >
                <Navigation className="h-4 w-4 mr-2" />
                Lokasi Saat Ini
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() => setIsAddingManually(!isAddingManually)}
                className="flex-1"
              >
                <Plus className="h-4 w-4 mr-2" />
                Input Manual
              </Button>
            </div>

            {/* Manual Input Form */}
            {isAddingManually && (
              <div className="space-y-3 p-3 border rounded-lg bg-gray-50">
                <Input
                  placeholder="Nama lokasi (opsional)"
                  value={newLocationName}
                  onChange={(e) => setNewLocationName(e.target.value)}
                />
                <div className="grid grid-cols-2 gap-2">
                  <Input
                    placeholder="Latitude"
                    type="number"
                    step="any"
                    value={newLocationLat}
                    onChange={(e) => setNewLocationLat(e.target.value)}
                  />
                  <Input
                    placeholder="Longitude"
                    type="number"
                    step="any"
                    value={newLocationLon}
                    onChange={(e) => setNewLocationLon(e.target.value)}
                  />
                </div>
                <div className="flex gap-2">
                  <Button
                    size="sm"
                    onClick={handleManualAdd}
                    disabled={!newLocationLat || !newLocationLon}
                  >
                    <CheckCircle2 className="h-4 w-4 mr-2" />
                    Tambah
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      setIsAddingManually(false)
                      setNewLocationName('')
                      setNewLocationLat('')
                      setNewLocationLon('')
                    }}
                  >
                    Batal
                  </Button>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Status Messages */}
        {!canAddMore && (
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3">
            <div className="flex items-center gap-2 text-yellow-800">
              <AlertCircle className="h-4 w-4" />
              <span className="text-sm">
                Maksimal {maxLocations} lokasi dapat dibandingkan
              </span>
            </div>
          </div>
        )}

        {selectedLocations.length < 2 && (
          <div className="bg-gray-50 border border-gray-200 rounded-lg p-3">
            <div className="flex items-center gap-2 text-gray-600">
              <Search className="h-4 w-4" />
              <span className="text-sm">
                Pilih minimal 2 lokasi untuk memulai perbandingan
              </span>
            </div>
          </div>
        )}

        {isAnalyzing && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
            <div className="flex items-center gap-2 text-blue-800">
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
              <span className="text-sm">Sedang menganalisis lokasi...</span>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  )
}