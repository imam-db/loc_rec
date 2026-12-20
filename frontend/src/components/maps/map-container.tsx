"use client"

import { useRef, useEffect, useState } from "react"
import maplibregl from "maplibre-gl"
import { cn } from "@/lib/utils"
import { LocationSearch } from "./location-search"
import { HeatmapLayer } from "./heatmap-layer"
import { MapPin, Navigation, ZoomIn, ZoomOut } from "lucide-react"
import { Button } from "@/components/ui/button"
import { HeatmapData } from "@/types"

interface MapContainerProps {
  onLocationSelect?: (lat: number, lon: number, address?: string) => void
  selectedLocations?: Array<{ lat: number; lon: number; id: string; address?: string }>
  heatmapData?: HeatmapData[]
  heatmapCategory?: string
  heatmapOpacity?: number
  heatmapVisible?: boolean
  onHeatmapHover?: (hexData: HeatmapData | null) => void
  flyToLocation?: { lat: number; lon: number; zoom?: number } | null
  mode?: 'single' | 'heatmap' | 'compare' | 'multi-branch'
  className?: string
  showSearch?: boolean
  showControls?: boolean
}

export function MapContainer({
  onLocationSelect,
  selectedLocations = [],
  heatmapData = [],
  heatmapCategory = '',
  heatmapOpacity = 0.7,
  heatmapVisible = true,
  onHeatmapHover,
  flyToLocation,
  mode = 'single',
  className,
  showSearch = true,
  showControls = true
}: MapContainerProps) {
  const mapContainer = useRef<HTMLDivElement>(null)
  const map = useRef<maplibregl.Map | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const currentMarkersRef = useRef<maplibregl.Marker[]>([])
  const [userLocation, setUserLocation] = useState<{ lat: number; lon: number } | null>(null)

  useEffect(() => {
    // Surabaya coordinates
    const SURABAYA_CENTER: [number, number] = [112.7521, -7.2575]
    const DEFAULT_ZOOM = 11
    if (!mapContainer.current || map.current) return

    // Initialize map
    map.current = new maplibregl.Map({
      container: mapContainer.current,
      style: {
        version: 8,
        sources: {
          'osm': {
            type: 'raster',
            tiles: [
              'https://tile.openstreetmap.org/{z}/{x}/{y}.png'
            ],
            tileSize: 256,
            attribution: '© OpenStreetMap contributors'
          }
        },
        layers: [
          {
            id: 'osm',
            type: 'raster',
            source: 'osm'
          }
        ]
      },
      center: SURABAYA_CENTER,
      zoom: DEFAULT_ZOOM,
      maxBounds: [
        [112.5, -7.5], // Southwest coordinates
        [113.0, -7.0]  // Northeast coordinates
      ]
    })

    // Add navigation controls
    map.current.addControl(new maplibregl.NavigationControl(), 'top-right')

    // Add geolocate control with better mobile support
    const geolocateControl = new maplibregl.GeolocateControl({
      positionOptions: {
        enableHighAccuracy: true,
        timeout: 10000,
        maximumAge: 60000
      },
      trackUserLocation: true,
      showAccuracyCircle: true
    })
    
    map.current.addControl(geolocateControl, 'top-right')
    
    // Listen for geolocation events
    geolocateControl.on('geolocate', (e) => {
      const { latitude, longitude } = e.coords
      setUserLocation({ lat: latitude, lon: longitude })
      
      // Auto-select user location if in single mode and no location selected
      if (mode === 'single' && !selectedLocations.length && onLocationSelect) {
        onLocationSelect(latitude, longitude, "Lokasi Anda")
      }
    })

    // Handle map load
    map.current.on('load', () => {
      setIsLoading(false)
    })

    // Handle click events for location selection
    if (onLocationSelect) {
      map.current.on('click', (e) => {
        const { lng, lat } = e.lngLat
        onLocationSelect(lat, lng, `${lat.toFixed(6)}, ${lng.toFixed(6)}`)
      })
    }

    // Get user location if available
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const { latitude, longitude } = position.coords
          setUserLocation({ lat: latitude, lon: longitude })
        },
        (error) => {
          console.log('Geolocation error:', error)
        },
        { enableHighAccuracy: true, timeout: 10000 }
      )
    }

    return () => {
      if (map.current) {
        map.current.remove()
        map.current = null
      }
    }
  }, [onLocationSelect])

  // Update markers when selectedLocations change
  useEffect(() => {
    if (!map.current) return

    // Remove existing markers
    currentMarkersRef.current.forEach(marker => marker.remove())
    currentMarkersRef.current = []

    // Add new markers
    const newMarkers: maplibregl.Marker[] = []
    
    selectedLocations.forEach((location, index) => {
      const el = document.createElement('div')
      el.className = 'w-8 h-8 bg-primary rounded-full border-2 border-white shadow-lg flex items-center justify-center text-white text-xs font-bold cursor-pointer hover:scale-110 transition-transform'
      el.textContent = (index + 1).toString()

      // Add popup with location info
      const popup = new maplibregl.Popup({ 
        offset: 25,
        closeButton: true,
        closeOnClick: false
      }).setHTML(`
        <div class="p-3 min-w-[200px]">
          <div class="flex items-center space-x-2 mb-2">
            <div class="w-3 h-3 bg-primary rounded-full"></div>
            <p class="font-semibold text-sm">Lokasi ${index + 1}</p>
          </div>
          <div class="space-y-1 text-xs text-gray-600">
            <p><strong>Koordinat:</strong> ${location.lat.toFixed(6)}, ${location.lon.toFixed(6)}</p>
            ${location.address ? `<p><strong>Alamat:</strong> ${location.address}</p>` : ''}
          </div>
        </div>
      `)

      const marker = new maplibregl.Marker(el)
        .setLngLat([location.lon, location.lat])
        .setPopup(popup)
        .addTo(map.current!)

      newMarkers.push(marker)
    })

    currentMarkersRef.current = newMarkers
  }, [selectedLocations])

  // Handle fly to location
  useEffect(() => {
    if (!map.current || !flyToLocation) return

    map.current.flyTo({
      center: [flyToLocation.lon, flyToLocation.lat],
      zoom: flyToLocation.zoom || 16,
      duration: 1500
    })
  }, [flyToLocation])

  // Handle search location selection
  const handleSearchLocationSelect = (lat: number, lon: number, address: string) => {
    if (!map.current) return

    // Fly to the selected location
    map.current.flyTo({
      center: [lon, lat],
      zoom: 16,
      duration: 1500
    })

    // Call the parent's location select handler
    if (onLocationSelect) {
      onLocationSelect(lat, lon, address)
    }
  }

  // Map control functions
  const zoomIn = () => {
    if (map.current) {
      map.current.zoomIn()
    }
  }

  const zoomOut = () => {
    if (map.current) {
      map.current.zoomOut()
    }
  }

  const goToUserLocation = () => {
    if (!map.current || !userLocation) return

    map.current.flyTo({
      center: [userLocation.lon, userLocation.lat],
      zoom: 16,
      duration: 1500
    })

    if (onLocationSelect) {
      onLocationSelect(userLocation.lat, userLocation.lon, "Lokasi Anda")
    }
  }

  return (
    <div className={cn("relative w-full h-full min-h-[400px]", className)}>
      {/* Search Bar */}
      {showSearch && (
        <div className="absolute top-4 left-4 right-4 z-10">
          <LocationSearch
            onLocationSelect={handleSearchLocationSelect}
            placeholder="Cari alamat di Surabaya..."
            className="max-w-md"
          />
        </div>
      )}

      {/* Map Container */}
      <div
        ref={mapContainer}
        className="w-full h-full rounded-lg overflow-hidden touch-manipulation"
        data-testid="map-container"
        style={{
          touchAction: 'pan-x pan-y',
          WebkitTouchCallout: 'none',
          WebkitUserSelect: 'none',
          userSelect: 'none'
        }}
      />

      {/* Custom Map Controls */}
      {showControls && (
        <div className="absolute top-4 right-4 z-10 flex flex-col space-y-2">
          <Button
            size="sm"
            variant="secondary"
            onClick={zoomIn}
            className="w-10 h-10 p-0 shadow-lg"
            title="Perbesar"
          >
            <ZoomIn className="h-4 w-4" />
          </Button>
          <Button
            size="sm"
            variant="secondary"
            onClick={zoomOut}
            className="w-10 h-10 p-0 shadow-lg"
            title="Perkecil"
          >
            <ZoomOut className="h-4 w-4" />
          </Button>
          {userLocation && (
            <Button
              size="sm"
              variant="secondary"
              onClick={goToUserLocation}
              className="w-10 h-10 p-0 shadow-lg"
              title="Lokasi Saya"
            >
              <Navigation className="h-4 w-4" />
            </Button>
          )}
        </div>
      )}
      
      {/* Heatmap Layer */}
      {mode === 'heatmap' && heatmapVisible && heatmapData.length > 0 && (
        <HeatmapLayer
          map={map.current}
          data={heatmapData}
          category={heatmapCategory}
          opacity={heatmapOpacity}
          onHexHover={onHeatmapHover}
        />
      )}

      {/* Loading Indicator */}
      {isLoading && (
        <div className="absolute inset-0 bg-background/80 flex items-center justify-center rounded-lg z-20">
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 border-2 border-primary border-t-transparent rounded-full animate-spin" />
            <span className="text-sm text-muted-foreground">Memuat peta...</span>
          </div>
        </div>
      )}

      {/* Mode Instructions */}
      <div className="absolute bottom-4 left-4 bg-background/90 backdrop-blur-sm rounded-lg p-3 shadow-lg max-w-xs">
        {mode === 'single' && (
          <div className="flex items-center space-x-2">
            <MapPin className="h-4 w-4 text-primary" />
            <p className="text-xs text-muted-foreground">
              Klik pada peta atau cari alamat untuk memilih lokasi
            </p>
          </div>
        )}
        {mode === 'compare' && (
          <div className="flex items-center space-x-2">
            <MapPin className="h-4 w-4 text-primary" />
            <p className="text-xs text-muted-foreground">
              Pilih hingga 3 lokasi untuk dibandingkan
            </p>
          </div>
        )}
        {mode === 'multi-branch' && (
          <div className="flex items-center space-x-2">
            <MapPin className="h-4 w-4 text-primary" />
            <p className="text-xs text-muted-foreground">
              Sistem akan menentukan lokasi optimal untuk cabang
            </p>
          </div>
        )}
        {mode === 'heatmap' && (
          <div className="flex items-center space-x-2">
            <MapPin className="h-4 w-4 text-primary" />
            <p className="text-xs text-muted-foreground">
              Lihat area dengan prospek terbaik berdasarkan kategori
            </p>
          </div>
        )}
      </div>
    </div>
  )
}