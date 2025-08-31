"use client"

import { useRef, useEffect, useState } from "react"
import maplibregl from "maplibre-gl"
import { cn } from "@/lib/utils"

interface MapContainerProps {
  onLocationSelect?: (lat: number, lon: number) => void
  selectedLocations?: Array<{ lat: number; lon: number; id: string }>
  heatmapData?: unknown[]
  mode?: 'single' | 'heatmap' | 'compare' | 'multi-branch'
  className?: string
}

export function MapContainer({
  onLocationSelect,
  selectedLocations = [],
  heatmapData = [],
  mode = 'single',
  className
}: MapContainerProps) {
  const mapContainer = useRef<HTMLDivElement>(null)
  const map = useRef<maplibregl.Map | null>(null)
  const [isLoading, setIsLoading] = useState(true)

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

    // Add geolocate control
    map.current.addControl(
      new maplibregl.GeolocateControl({
        positionOptions: {
          enableHighAccuracy: true
        },
        trackUserLocation: true
      }),
      'top-right'
    )

    // Handle map load
    map.current.on('load', () => {
      setIsLoading(false)
    })

    // Handle click events for location selection
    if (onLocationSelect) {
      map.current.on('click', (e) => {
        const { lng, lat } = e.lngLat
        onLocationSelect(lat, lng)
      })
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
    const existingMarkers = document.querySelectorAll('.maplibregl-marker')
    existingMarkers.forEach(marker => marker.remove())

    // Add new markers
    selectedLocations.forEach((location, index) => {
      const el = document.createElement('div')
      el.className = 'w-6 h-6 bg-primary rounded-full border-2 border-white shadow-lg flex items-center justify-center text-white text-xs font-bold'
      el.textContent = (index + 1).toString()

      new maplibregl.Marker(el)
        .setLngLat([location.lon, location.lat])
        .addTo(map.current!)

      // Add popup with location info
      const popup = new maplibregl.Popup({ offset: 25 })
        .setHTML(`
          <div class="p-2">
            <p class="font-semibold">Lokasi ${index + 1}</p>
            <p class="text-sm text-gray-600">
              ${location.lat.toFixed(6)}, ${location.lon.toFixed(6)}
            </p>
          </div>
        `)

      new maplibregl.Marker(el)
        .setLngLat([location.lon, location.lat])
        .setPopup(popup)
        .addTo(map.current!)
    })
  }, [selectedLocations])

  // Handle heatmap data
  useEffect(() => {
    if (!map.current || !heatmapData.length) return

    // Add heatmap layer logic here
    // This will be implemented in later tasks
  }, [heatmapData])

  return (
    <div className={cn("relative w-full h-full min-h-[400px]", className)}>
      <div
        ref={mapContainer}
        className="w-full h-full rounded-lg overflow-hidden"
        data-testid="map-container"
      />
      
      {isLoading && (
        <div className="absolute inset-0 bg-background/80 flex items-center justify-center rounded-lg">
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 border-2 border-primary border-t-transparent rounded-full animate-spin" />
            <span className="text-sm text-muted-foreground">Memuat peta...</span>
          </div>
        </div>
      )}

      {mode === 'single' && (
        <div className="absolute bottom-4 left-4 bg-background/90 backdrop-blur-sm rounded-lg p-3 shadow-lg">
          <p className="text-xs text-muted-foreground">
            Klik pada peta untuk memilih lokasi
          </p>
        </div>
      )}
    </div>
  )
}