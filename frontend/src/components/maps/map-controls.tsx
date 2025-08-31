"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { 
  ZoomIn, 
  ZoomOut, 
  Navigation, 
  Layers, 
  Settings,
  RotateCcw,
  Maximize,
  Eye,
  EyeOff
} from "lucide-react"
import { cn } from "@/lib/utils"

interface MapControlsProps {
  onZoomIn: () => void
  onZoomOut: () => void
  onGoToUserLocation: () => void
  onResetView?: () => void
  onToggleFullscreen?: () => void
  showLayerControls?: boolean
  showHeatmap?: boolean
  onToggleHeatmap?: (show: boolean) => void
  heatmapOpacity?: number
  onHeatmapOpacityChange?: (opacity: number) => void
  className?: string
  userLocationAvailable?: boolean
}

export function MapControls({
  onZoomIn,
  onZoomOut,
  onGoToUserLocation,
  onResetView,
  onToggleFullscreen,
  showLayerControls = false,
  showHeatmap = false,
  onToggleHeatmap,
  heatmapOpacity = 0.7,
  onHeatmapOpacityChange,
  className,
  userLocationAvailable = false
}: MapControlsProps) {
  const [showAdvanced, setShowAdvanced] = useState(false)

  return (
    <div className={cn("flex flex-col space-y-2", className)}>
      {/* Basic Controls */}
      <Card className="shadow-lg">
        <CardContent className="p-2 space-y-1">
          <Button
            size="sm"
            variant="ghost"
            onClick={onZoomIn}
            className="w-full justify-start touch-manipulation"
            title="Perbesar"
          >
            <ZoomIn className="h-4 w-4 mr-2" />
            <span className="hidden sm:inline">Zoom In</span>
            <span className="sm:hidden">Perbesar</span>
          </Button>
          
          <Button
            size="sm"
            variant="ghost"
            onClick={onZoomOut}
            className="w-full justify-start touch-manipulation"
            title="Perkecil"
          >
            <ZoomOut className="h-4 w-4 mr-2" />
            <span className="hidden sm:inline">Zoom Out</span>
            <span className="sm:hidden">Perkecil</span>
          </Button>

          {userLocationAvailable && (
            <Button
              size="sm"
              variant="ghost"
              onClick={onGoToUserLocation}
              className="w-full justify-start"
              title="Ke Lokasi Saya"
            >
              <Navigation className="h-4 w-4 mr-2" />
              Lokasi Saya
            </Button>
          )}

          {onResetView && (
            <Button
              size="sm"
              variant="ghost"
              onClick={onResetView}
              className="w-full justify-start"
              title="Reset Tampilan"
            >
              <RotateCcw className="h-4 w-4 mr-2" />
              Reset
            </Button>
          )}

          {onToggleFullscreen && (
            <Button
              size="sm"
              variant="ghost"
              onClick={onToggleFullscreen}
              className="w-full justify-start"
              title="Layar Penuh"
            >
              <Maximize className="h-4 w-4 mr-2" />
              Fullscreen
            </Button>
          )}
        </CardContent>
      </Card>

      {/* Layer Controls */}
      {showLayerControls && (
        <Card className="shadow-lg">
          <CardContent className="p-2 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium">Layer</span>
              <Layers className="h-4 w-4 text-muted-foreground" />
            </div>

            {onToggleHeatmap && (
              <div className="space-y-2">
                <Button
                  size="sm"
                  variant="ghost"
                  onClick={() => onToggleHeatmap(!showHeatmap)}
                  className="w-full justify-start"
                >
                  {showHeatmap ? (
                    <EyeOff className="h-4 w-4 mr-2" />
                  ) : (
                    <Eye className="h-4 w-4 mr-2" />
                  )}
                  {showHeatmap ? 'Sembunyikan' : 'Tampilkan'} Heatmap
                </Button>

                {showHeatmap && onHeatmapOpacityChange && (
                  <div className="px-2">
                    <label className="text-xs text-muted-foreground block mb-1">
                      Opacity: {Math.round(heatmapOpacity * 100)}%
                    </label>
                    <input
                      type="range"
                      min="0"
                      max="1"
                      step="0.1"
                      value={heatmapOpacity}
                      onChange={(e) => onHeatmapOpacityChange(parseFloat(e.target.value))}
                      className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                    />
                  </div>
                )}
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Advanced Controls Toggle */}
      <Button
        size="sm"
        variant="outline"
        onClick={() => setShowAdvanced(!showAdvanced)}
        className="w-full"
      >
        <Settings className="h-4 w-4 mr-2" />
        {showAdvanced ? 'Sembunyikan' : 'Tampilkan'} Pengaturan
      </Button>

      {/* Advanced Controls */}
      {showAdvanced && (
        <Card className="shadow-lg">
          <CardContent className="p-2 space-y-2">
            <div className="text-sm font-medium mb-2">Pengaturan Peta</div>
            
            <div className="space-y-2 text-xs text-muted-foreground">
              <p>• Klik dan drag untuk menggeser peta</p>
              <p>• Scroll untuk zoom in/out</p>
              <p>• Klik kanan untuk menu konteks</p>
              <p>• Double-click untuk zoom ke lokasi</p>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}