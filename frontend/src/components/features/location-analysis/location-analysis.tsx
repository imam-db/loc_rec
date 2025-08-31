"use client"

import React from 'react'
import { cn } from '@/lib/utils'
import { LocationScore } from '@/types'
import { ScoreCard } from './score-card'
// FactorsList component inlined temporarily due to module resolution issues
import { RecommendationPanel } from './recommendation-panel'
import { Card, CardContent } from '@/components/ui/card'
import { AlertCircle, RefreshCw } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { TrendingUp, TrendingDown, Minus, Info } from 'lucide-react'

// FactorsList component inlined temporarily due to module resolution issues
function FactorsList({ factors, loading, className }: { factors: any[], loading?: boolean, className?: string }) {
  if (loading) {
    return (
      <Card className={cn("w-full", className)}>
        <CardContent className="p-6">
          <div className="flex items-center gap-2 mb-4">
            <div className="h-5 w-5 animate-spin rounded-full border-2 border-primary border-t-transparent" />
            <span>Menganalisis Faktor...</span>
          </div>
          <div className="space-y-3">
            {[1, 2, 3].map((i) => (
              <div key={i} className="flex items-center gap-3 p-3 rounded-lg border">
                <div className="h-8 w-8 animate-pulse rounded-full bg-gray-200" />
                <div className="flex-1 space-y-2">
                  <div className="h-4 w-3/4 animate-pulse rounded bg-gray-200" />
                  <div className="h-3 w-1/2 animate-pulse rounded bg-gray-200" />
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!factors || factors.length === 0) {
    return (
      <Card className={cn("w-full", className)}>
        <CardContent className="p-6">
          <div className="text-center text-gray-500 py-8">
            <Info className="h-8 w-8 mx-auto mb-2 text-gray-400" />
            <p>Belum ada data faktor untuk ditampilkan</p>
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card className={cn("w-full", className)}>
      <CardContent className="p-6">
        <h3 className="font-semibold mb-4">Faktor Analisis</h3>
        <div className="space-y-3">
          {factors.map((factor: any, index: number) => {
            const isPositive = factor.impact === 'positive'
            const isNegative = factor.impact === 'negative'
            
            return (
              <div
                key={index}
                className={cn(
                  "flex items-start gap-3 p-4 rounded-lg border-2 transition-all duration-200",
                  isPositive && "bg-green-50 border-green-200",
                  isNegative && "bg-red-50 border-red-200",
                  !isPositive && !isNegative && "bg-gray-50 border-gray-200"
                )}
              >
                <div className={cn(
                  "flex-shrink-0 p-2 rounded-full",
                  isPositive && "bg-green-100",
                  isNegative && "bg-red-100",
                  !isPositive && !isNegative && "bg-gray-100"
                )}>
                  {isPositive && <TrendingUp className="h-4 w-4 text-green-600" />}
                  {isNegative && <TrendingDown className="h-4 w-4 text-red-600" />}
                  {!isPositive && !isNegative && <Minus className="h-4 w-4 text-gray-600" />}
                </div>

                <div className="flex-1 min-w-0">
                  <div className="flex items-start justify-between gap-2 mb-2">
                    <h4 className="font-medium text-gray-900 text-sm">
                      {factor.name}
                    </h4>
                    <Badge 
                      variant={isPositive ? 'default' : isNegative ? 'destructive' : 'secondary'}
                      className="text-xs"
                    >
                      {factor.score}/10
                    </Badge>
                  </div>
                  
                  <div className="space-y-1">
                    <p className="text-sm font-medium text-gray-700">
                      {factor.value}
                    </p>
                    <p className="text-xs text-gray-600">
                      {factor.description}
                    </p>
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      </CardContent>
    </Card>
  )
}

interface LocationAnalysisProps {
  score?: LocationScore
  loading?: boolean
  error?: string | null
  onRetry?: () => void
  isOffline?: boolean
  className?: string
}

export function LocationAnalysis({ 
  score, 
  loading, 
  error, 
  onRetry, 
  isOffline,
  className 
}: LocationAnalysisProps) {
  // Global error state
  if (error && !loading) {
    return (
      <div className={cn("w-full space-y-4", className)}>
        <Card className="border-red-200 bg-red-50">
          <CardContent className="p-6">
            <div className="flex items-start gap-4">
              <AlertCircle className="h-6 w-6 text-red-600 flex-shrink-0 mt-0.5" />
              <div className="flex-1">
                <h3 className="font-semibold text-red-900 mb-2">
                  Gagal Memuat Analisis Lokasi
                </h3>
                <p className="text-red-800 text-sm mb-4">
                  {error || 'Terjadi kesalahan saat menganalisis lokasi. Silakan coba lagi.'}
                </p>
                {onRetry && (
                  <Button 
                    onClick={onRetry}
                    variant="outline"
                    size="sm"
                    className="border-red-300 text-red-700 hover:bg-red-100"
                  >
                    <RefreshCw className="h-4 w-4 mr-2" />
                    Coba Lagi
                  </Button>
                )}
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className={cn("w-full space-y-4 md:space-y-6", className)}>
      {/* Mobile-first responsive grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 md:gap-6">
        {/* Score Card - Full width on mobile, left column on desktop */}
        <div className="lg:col-span-1">
          <ScoreCard 
            score={score} 
            loading={loading} 
            error={error}
            onRetry={onRetry}
            isOffline={isOffline}
            className="h-full"
          />
        </div>

        {/* Factors List - Full width on mobile, right column on desktop */}
        <div className="lg:col-span-1">
          <FactorsList 
            factors={score?.factors || []} 
            loading={loading}
            error={error}
            onRetry={onRetry}
            className="h-full"
          />
        </div>
      </div>

      {/* Recommendation Panel - Full width on all screens */}
      <div className="w-full">
        <RecommendationPanel 
          score={score} 
          loading={loading}
          error={error}
          onRetry={onRetry}
          className="w-full"
        />
      </div>

      {/* Mobile-specific improvements and tips */}
      <div className="block md:hidden space-y-3">
        {score && !loading && !error && (
          <Card className="bg-blue-50 border-blue-200">
            <CardContent className="p-3">
              <div className="text-center space-y-2">
                <p className="text-xs text-blue-800">
                  💡 <strong>Tips untuk survei lapangan:</strong>
                </p>
                <div className="text-xs text-blue-700 space-y-1">
                  <p>• Screenshot hasil ini untuk referensi</p>
                  <p>• Kunjungi lokasi pada jam sibuk</p>
                  <p>• Perhatikan aksesibilitas dan parkir</p>
                  <p>• Cek kompetitor dalam radius 500m</p>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Network status indicator for mobile */}
        {isOffline && (
          <Card className="bg-red-50 border-red-200">
            <CardContent className="p-3">
              <div className="flex items-center gap-2 text-red-700">
                <div className="h-2 w-2 rounded-full bg-red-500 animate-pulse"></div>
                <p className="text-xs font-medium">Mode Offline - Beberapa fitur terbatas</p>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Performance tip for mobile */}
        {!isOffline && (
          <Card className="bg-green-50 border-green-200">
            <CardContent className="p-3">
              <div className="flex items-center gap-2 text-green-700">
                <div className="h-2 w-2 rounded-full bg-green-500"></div>
                <p className="text-xs">Terhubung - Semua fitur tersedia</p>
              </div>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  )
}

// Export individual components for flexibility
export { ScoreCard, FactorsList, RecommendationPanel }