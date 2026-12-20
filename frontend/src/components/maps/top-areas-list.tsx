"use client"

import { TopArea } from "@/types"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { MapPin, TrendingUp, Star } from "lucide-react"
import { cn } from "@/lib/utils"

interface TopAreasListProps {
  areas: TopArea[]
  isLoading?: boolean
  onAreaClick?: (area: TopArea) => void
  className?: string
}

export function TopAreasList({ 
  areas, 
  isLoading = false, 
  onAreaClick,
  className 
}: TopAreasListProps) {
  if (isLoading) {
    return (
      <Card className={className}>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <TrendingUp className="h-5 w-5" />
            <span>Area Terbaik</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {[...Array(5)].map((_, i) => (
              <div key={i} className="animate-pulse">
                <div className="flex items-center justify-between mb-2">
                  <div className="h-4 bg-gray-200 rounded w-24"></div>
                  <div className="h-6 bg-gray-200 rounded w-12"></div>
                </div>
                <div className="h-3 bg-gray-200 rounded w-full mb-1"></div>
                <div className="h-3 bg-gray-200 rounded w-3/4"></div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!areas.length) {
    return (
      <Card className={className}>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <TrendingUp className="h-5 w-5" />
            <span>Area Terbaik</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8">
            <MapPin className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
            <p className="text-sm text-muted-foreground">
              Pilih kategori bisnis untuk melihat area dengan prospek terbaik
            </p>
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card className={className}>
      <CardHeader>
        <CardTitle className="flex items-center space-x-2">
          <TrendingUp className="h-5 w-5" />
          <span>Area Terbaik</span>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          {areas.map((area, index) => (
            <div
              key={`${area.lat}-${area.lon}-${index}`}
              className={cn(
                "p-3 rounded-lg border transition-all duration-200",
                onAreaClick && "cursor-pointer hover:shadow-md hover:border-primary/50",
                index === 0 && "bg-gradient-to-r from-yellow-50 to-orange-50 border-yellow-200"
              )}
              onClick={() => onAreaClick?.(area)}
            >
              <div className="flex items-start justify-between mb-2">
                <div className="flex items-center space-x-2">
                  {index === 0 && <Star className="h-4 w-4 text-yellow-500 fill-current" />}
                  <span className="font-medium text-sm">
                    #{index + 1} {area.area_name}
                  </span>
                </div>
                <Badge 
                  variant={getScoreBadgeVariant(area.score)}
                  className="text-xs"
                >
                  {Math.round(area.score)}
                </Badge>
              </div>
              
              <p className="text-xs text-muted-foreground mb-2 line-clamp-2">
                {area.description}
              </p>
              
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-1 text-xs text-muted-foreground">
                  <MapPin className="h-3 w-3" />
                  <span>{area.lat.toFixed(4)}, {area.lon.toFixed(4)}</span>
                </div>
                
                {onAreaClick && (
                  <Button 
                    size="sm" 
                    variant="ghost" 
                    className="h-6 px-2 text-xs"
                  >
                    Lihat
                  </Button>
                )}
              </div>
            </div>
          ))}
        </div>
        
        {areas.length > 0 && (
          <div className="mt-4 pt-3 border-t">
            <p className="text-xs text-muted-foreground text-center">
              Menampilkan {areas.length} area teratas berdasarkan skor prospek
            </p>
          </div>
        )}
      </CardContent>
    </Card>
  )
}

// Helper function to get badge variant based on score
function getScoreBadgeVariant(score: number): "default" | "secondary" | "destructive" | "outline" {
  if (score >= 80) return "default" // Green for high scores
  if (score >= 60) return "secondary" // Blue for medium scores  
  if (score >= 40) return "outline" // Gray for low-medium scores
  return "destructive" // Red for low scores
}