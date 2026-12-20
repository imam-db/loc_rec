"use client"

import { useEffect, useRef, useCallback } from "react"
import maplibregl from "maplibre-gl"
import { HeatmapData } from "@/types"

interface HeatmapLayerProps {
  map: maplibregl.Map | null
  data: HeatmapData[]
  category: string
  opacity: number
  onHexHover?: (hexData: HeatmapData | null) => void
}

export function HeatmapLayer({ 
  map, 
  data, 
  category, 
  opacity, 
  onHexHover 
}: HeatmapLayerProps) {
  const layerIdRef = useRef(`heatmap-${category}`)
  const sourceIdRef = useRef(`heatmap-source-${category}`)
  const hoveredHexIdRef = useRef<string | null>(null)
  const dataRef = useRef<HeatmapData[]>(data)
  const popupRef = useRef<maplibregl.Popup | null>(null)
  
  // Update data ref when data changes
  useEffect(() => {
    dataRef.current = data
  }, [data])

  // Stable event handlers
  const handleMouseEnter = useCallback((e: maplibregl.MapMouseEvent) => {
    if (!map) return
    
    const features = map.queryRenderedFeatures(e.point, {
      layers: [`${layerIdRef.current}-circles`]
    })
    
    if (!features.length) return
    
    const properties = features[0].properties
    if (!properties) return

    map.getCanvas().style.cursor = 'pointer'
    hoveredHexIdRef.current = properties.h3_id

    // Create popup with scroll prevention
     popupRef.current = new maplibregl.Popup({
       closeButton: false,
       closeOnClick: false,
       offset: 15,
       className: 'heatmap-popup'
     })
       .setLngLat(e.lngLat)
       .setHTML(`
         <div class="p-3 min-w-[200px] pointer-events-auto" style="pointer-events: auto; user-select: none;">
           <div class="flex items-center justify-between mb-2">
             <span class="text-sm font-semibold">${properties.area_name || 'Area'}</span>
             <span class="text-lg font-bold text-primary">${Math.round(properties.score)}</span>
           </div>
           <div class="text-xs text-gray-600 space-y-1">
             <p><strong>Kategori:</strong> ${getCategoryLabel(properties.category)}</p>
             <p><strong>Kepadatan:</strong> ${properties.pop_density ? Math.round(properties.pop_density).toLocaleString() + ' jiwa/km²' : 'N/A'}</p>
             <p><strong>Kompetitor:</strong> ${properties.competitor_count || 0} bisnis</p>
             ${properties.area_name ? `<p><strong>H3 ID:</strong> ${properties.h3_id}</p>` : ''}
           </div>
         </div>
       `)
       .addTo(map)

    // Prevent scroll events on popup with stronger event prevention
    const popupElement = popupRef.current.getElement()
    if (popupElement) {
      // Prevent all scroll-related events
      const preventScrollEvents = (e: Event) => {
        e.stopPropagation()
        e.preventDefault()
        return false
      }
      
      // Add multiple event listeners for comprehensive scroll prevention
      popupElement.addEventListener('wheel', preventScrollEvents, { passive: false, capture: true })
      popupElement.addEventListener('mousewheel', preventScrollEvents, { passive: false, capture: true })
      popupElement.addEventListener('DOMMouseScroll', preventScrollEvents, { passive: false, capture: true })
      popupElement.addEventListener('touchmove', preventScrollEvents, { passive: false, capture: true })
      popupElement.addEventListener('touchstart', (e) => e.stopPropagation(), { passive: false, capture: true })
      popupElement.addEventListener('touchend', (e) => e.stopPropagation(), { passive: false, capture: true })
      
      // Prevent keyboard scroll events
      popupElement.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowUp' || e.key === 'ArrowDown' || e.key === 'PageUp' || e.key === 'PageDown' || e.key === 'Home' || e.key === 'End') {
          e.stopPropagation()
          e.preventDefault()
        }
      }, { passive: false, capture: true })
      
      // Set CSS to prevent any scrolling
      popupElement.style.overflow = 'hidden'
      popupElement.style.pointerEvents = 'auto'
      popupElement.style.userSelect = 'none'
    }

    // Call hover callback
    if (onHexHover) {
      const hexData = dataRef.current.find(hex => hex.h3_id === properties.h3_id)
      if (hexData) {
        onHexHover(hexData)
      }
    }
  }, [map, onHexHover])

  const handleMouseLeave = useCallback(() => {
     if (!map) return
     
     map.getCanvas().style.cursor = ''
     hoveredHexIdRef.current = null

     if (popupRef.current) {
       popupRef.current.remove()
       popupRef.current = null
     }
 
     if (onHexHover) {
       onHexHover(null)
     }
   }, [map, onHexHover])

  useEffect(() => {
    if (!map || !data.length) return

    const layerId = layerIdRef.current
    const sourceId = sourceIdRef.current

    // Remove existing layer and source if they exist
    if (map.getLayer(layerId)) {
      map.removeLayer(layerId)
    }
    if (map.getSource(sourceId)) {
      map.removeSource(sourceId)
    }

    // Convert heatmap data to GeoJSON
    const geojsonData = {
      type: 'FeatureCollection' as const,
      features: data.map((hex) => ({
        type: 'Feature' as const,
        properties: {
          h3_id: hex.h3_id,
          score: hex.score,
          category: hex.category,
        },
        geometry: {
          type: 'Point' as const,
          coordinates: [hex.lon, hex.lat],
        },
      })),
    }

    // Add source
    map.addSource(sourceId, {
      type: 'geojson',
      data: geojsonData,
    })

    // Add heatmap layer
    map.addLayer({
      id: layerId,
      type: 'heatmap',
      source: sourceId,
      maxzoom: 15,
      paint: {
        // Increase the heatmap weight based on score
        'heatmap-weight': [
          'interpolate',
          ['linear'],
          ['get', 'score'],
          0, 0,
          100, 1
        ],
        // Increase the heatmap color weight weight by zoom level
        // heatmap-intensity is a multiplier on top of heatmap-weight
        'heatmap-intensity': [
          'interpolate',
          ['linear'],
          ['zoom'],
          0, 1,
          15, 3
        ],
        // Color ramp for heatmap. Domain is 0 (low) to 1 (high).
        // Begin color ramp at 0-stop with a 0-transparancy color
        // to create a blur-like effect.
        'heatmap-color': [
          'interpolate',
          ['linear'],
          ['heatmap-density'],
          0, 'rgba(33,102,172,0)',
          0.2, 'rgb(103,169,207)',
          0.4, 'rgb(209,229,240)',
          0.6, 'rgb(253,219,199)',
          0.8, 'rgb(239,138,98)',
          1, 'rgb(178,24,43)'
        ],
        // Adjust the heatmap radius by zoom level
        'heatmap-radius': [
          'interpolate',
          ['linear'],
          ['zoom'],
          0, 2,
          15, 20
        ],
        // Transition from heatmap to circle layer by zoom level
        'heatmap-opacity': [
          'interpolate',
          ['linear'],
          ['zoom'],
          7, opacity,
          15, 0
        ]
      }
    })

    // Add a circle layer for individual points at high zoom levels
    const circleLayerId = `${layerId}-circles`
    map.addLayer({
      id: circleLayerId,
      type: 'circle',
      source: sourceId,
      minzoom: 14,
      paint: {
        // Size circle radius by score and zoom level
        'circle-radius': [
          'interpolate',
          ['linear'],
          ['zoom'],
          14, [
            'interpolate',
            ['linear'],
            ['get', 'score'],
            0, 4,
            100, 12
          ],
          18, [
            'interpolate',
            ['linear'],
            ['get', 'score'],
            0, 8,
            100, 24
          ]
        ],
        // Color circle by score
        'circle-color': [
          'interpolate',
          ['linear'],
          ['get', 'score'],
          0, '#ef4444', // red for low scores
          30, '#f97316', // orange
          50, '#eab308', // yellow
          70, '#84cc16', // lime
          100, '#22c55e' // green for high scores
        ],
        'circle-stroke-color': 'white',
        'circle-stroke-width': 1,
        'circle-opacity': [
          'interpolate',
          ['linear'],
          ['zoom'],
          14, 0,
          15, opacity
        ]
      }
    })

    // Add hover effects

    // Add event listeners
    map.on('mouseenter', circleLayerId, handleMouseEnter)
    map.on('mouseleave', circleLayerId, handleMouseLeave)

    // Cleanup function
     return () => {
       if (popupRef.current) {
         popupRef.current.remove()
         popupRef.current = null
       }
       
       map.off('mouseenter', circleLayerId, handleMouseEnter)
       map.off('mouseleave', circleLayerId, handleMouseLeave)

      if (map.getLayer(circleLayerId)) {
        map.removeLayer(circleLayerId)
      }
      if (map.getLayer(layerId)) {
        map.removeLayer(layerId)
      }
      if (map.getSource(sourceId)) {
        map.removeSource(sourceId)
      }
    }
  }, [map, data, category, opacity, handleMouseEnter, handleMouseLeave])

  // Update opacity when it changes
  useEffect(() => {
    if (!map) return

    const layerId = layerIdRef.current
    const circleLayerId = `${layerId}-circles`

    if (map.getLayer(layerId)) {
      map.setPaintProperty(layerId, 'heatmap-opacity', [
        'interpolate',
        ['linear'],
        ['zoom'],
        7, opacity,
        15, 0
      ])
    }

    if (map.getLayer(circleLayerId)) {
      map.setPaintProperty(circleLayerId, 'circle-opacity', [
        'interpolate',
        ['linear'],
        ['zoom'],
        14, 0,
        15, opacity
      ])
    }
  }, [map, opacity])

  return null
}

// Helper function to get category label
function getCategoryLabel(category: string): string {
  const categoryMap: Record<string, string> = {
    coffee_shop: 'Kedai Kopi',
    restaurant: 'Restoran',
    laundry: 'Laundry',
    barbershop: 'Barbershop',
    fried_chicken: 'Ayam Goreng',
  }
  return categoryMap[category] || category
}