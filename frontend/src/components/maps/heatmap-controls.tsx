"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Slider } from "@/components/ui/slider"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Settings, Eye, EyeOff, RefreshCw } from "lucide-react"
import { BUSINESS_CATEGORIES } from "@/lib/api"
import { cn } from "@/lib/utils"

interface HeatmapControlsProps {
  selectedCategory: string
  onCategoryChange: (category: string) => void
  opacity: number
  onOpacityChange: (opacity: number) => void
  isVisible: boolean
  onToggleVisibility: (visible: boolean) => void
  isLoading?: boolean
  onRefresh?: () => void
  totalHexes?: number
  avgScore?: number
  className?: string
}

export function HeatmapControls({
  selectedCategory,
  onCategoryChange,
  opacity,
  onOpacityChange,
  isVisible,
  onToggleVisibility,
  isLoading = false,
  onRefresh,
  totalHexes,
  avgScore,
  className
}: HeatmapControlsProps) {
  return (
    <Card className={className}>
      <CardHeader>
        <CardTitle className="flex items-center space-x-2">
          <Settings className="h-5 w-5" />
          <span>Pengaturan Heatmap</span>
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Category Selection */}
        <div className="space-y-2">
          <label className="text-sm font-medium">Kategori Bisnis</label>
          <Select 
            value={selectedCategory} 
            onValueChange={onCategoryChange}
            disabled={isLoading}
          >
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

        {/* Visibility Toggle */}
        <div className="space-y-2">
          <label className="text-sm font-medium">Tampilan</label>
          <div className="flex items-center space-x-2">
            <Button
              size="sm"
              variant={isVisible ? "default" : "outline"}
              onClick={() => onToggleVisibility(!isVisible)}
              disabled={isLoading || !selectedCategory}
              className="flex-1"
            >
              {isVisible ? (
                <>
                  <Eye className="h-4 w-4 mr-2" />
                  Tampil
                </>
              ) : (
                <>
                  <EyeOff className="h-4 w-4 mr-2" />
                  Tersembunyi
                </>
              )}
            </Button>
            
            {onRefresh && (
              <Button
                size="sm"
                variant="outline"
                onClick={onRefresh}
                disabled={isLoading}
                className="px-3"
              >
                <RefreshCw className={cn("h-4 w-4", isLoading && "animate-spin")} />
              </Button>
            )}
          </div>
        </div>

        {/* Opacity Control */}
        {isVisible && (
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <label className="text-sm font-medium">Transparansi</label>
              <span className="text-sm text-muted-foreground">
                {Math.round(opacity * 100)}%
              </span>
            </div>
            <Slider
              value={[opacity]}
              onValueChange={(value) => onOpacityChange(value[0])}
              max={1}
              min={0.1}
              step={0.1}
              className="w-full"
              disabled={isLoading}
            />
          </div>
        )}

        {/* Statistics */}
        {selectedCategory && (totalHexes !== undefined || avgScore !== undefined) && (
          <div className="space-y-2 pt-2 border-t">
            <label className="text-sm font-medium">Statistik</label>
            <div className="grid grid-cols-2 gap-2">
              {totalHexes !== undefined && (
                <div className="text-center p-2 bg-muted rounded-lg">
                  <div className="text-lg font-bold">{totalHexes.toLocaleString()}</div>
                  <div className="text-xs text-muted-foreground">Area</div>
                </div>
              )}
              {avgScore !== undefined && (
                <div className="text-center p-2 bg-muted rounded-lg">
                  <div className="text-lg font-bold">{Math.round(avgScore)}</div>
                  <div className="text-xs text-muted-foreground">Rata-rata</div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Legend */}
        {isVisible && selectedCategory && (
          <div className="space-y-2 pt-2 border-t">
            <label className="text-sm font-medium">Legenda Skor</label>
            <div className="space-y-1">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 bg-green-500 rounded"></div>
                  <span className="text-xs">Sangat Baik</span>
                </div>
                <Badge variant="default" className="text-xs">80-100</Badge>
              </div>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 bg-lime-400 rounded"></div>
                  <span className="text-xs">Baik</span>
                </div>
                <Badge variant="secondary" className="text-xs">60-79</Badge>
              </div>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 bg-yellow-400 rounded"></div>
                  <span className="text-xs">Sedang</span>
                </div>
                <Badge variant="outline" className="text-xs">40-59</Badge>
              </div>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 bg-orange-400 rounded"></div>
                  <span className="text-xs">Kurang</span>
                </div>
                <Badge variant="outline" className="text-xs">20-39</Badge>
              </div>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 bg-red-500 rounded"></div>
                  <span className="text-xs">Buruk</span>
                </div>
                <Badge variant="destructive" className="text-xs">0-19</Badge>
              </div>
            </div>
          </div>
        )}

        {/* Loading State */}
        {isLoading && (
          <div className="flex items-center justify-center py-4">
            <div className="flex items-center space-x-2">
              <div className="w-4 h-4 border-2 border-primary border-t-transparent rounded-full animate-spin" />
              <span className="text-sm text-muted-foreground">Memuat data...</span>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  )
}