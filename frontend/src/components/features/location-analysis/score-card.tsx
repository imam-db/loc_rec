"use client"

import React from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils'
import { LocationScore } from '@/types'
import { CheckCircle, AlertCircle, XCircle, RefreshCw, Wifi, WifiOff } from 'lucide-react'

interface ScoreCardProps {
  score?: LocationScore
  loading?: boolean
  error?: string | null
  onRetry?: () => void
  isOffline?: boolean
  className?: string
}

// Helper function to get score color and icon
const getScoreIndicator = (score: number) => {
  if (score >= 80) {
    return {
      color: 'bg-green-500',
      textColor: 'text-green-700',
      bgColor: 'bg-green-50',
      borderColor: 'border-green-200',
      icon: CheckCircle,
      label: 'Sangat Baik'
    }
  } else if (score >= 60) {
    return {
      color: 'bg-yellow-500',
      textColor: 'text-yellow-700',
      bgColor: 'bg-yellow-50',
      borderColor: 'border-yellow-200',
      icon: AlertCircle,
      label: 'Baik'
    }
  } else if (score >= 40) {
    return {
      color: 'bg-orange-500',
      textColor: 'text-orange-700',
      bgColor: 'bg-orange-50',
      borderColor: 'border-orange-200',
      icon: AlertCircle,
      label: 'Cukup'
    }
  } else {
    return {
      color: 'bg-red-500',
      textColor: 'text-red-700',
      bgColor: 'bg-red-50',
      borderColor: 'border-red-200',
      icon: XCircle,
      label: 'Kurang'
    }
  }
}

// Helper function to get confidence indicator
const getConfidenceIndicator = (confidence: number) => {
  if (confidence >= 0.8) {
    return { color: 'text-green-600', label: 'Tinggi' }
  } else if (confidence >= 0.6) {
    return { color: 'text-yellow-600', label: 'Sedang' }
  } else {
    return { color: 'text-red-600', label: 'Rendah' }
  }
}

export function ScoreCard({ score, loading, error, onRetry, isOffline, className }: ScoreCardProps) {
  if (loading) {
    return (
      <Card className={cn("w-full", className)}>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-sm sm:text-base">
            <div className="h-5 w-5 sm:h-6 sm:w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
            <span className="truncate">Menganalisis Lokasi...</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {/* Enhanced loading animation for mobile */}
            <div className="flex items-center justify-center p-6 sm:p-8">
              <div className="relative">
                <div className="h-20 w-20 sm:h-24 sm:w-24 animate-pulse rounded-full bg-gray-200" />
                <div className="absolute inset-0 h-20 w-20 sm:h-24 sm:w-24 animate-ping rounded-full bg-blue-200 opacity-20" />
              </div>
            </div>
            <div className="space-y-2">
              <div className="h-3 sm:h-4 w-3/4 animate-pulse rounded bg-gray-200" />
              <div className="h-3 sm:h-4 w-1/2 animate-pulse rounded bg-gray-200" />
              <div className="h-3 sm:h-4 w-2/3 animate-pulse rounded bg-gray-200" />
            </div>
            {/* Progress indicator for mobile users */}
            <div className="block sm:hidden">
              <div className="text-center text-xs text-gray-500 mt-4">
                <p>Memproses data lokasi...</p>
                <p className="mt-1">Estimasi: 2-3 detik</p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (error) {
    return (
      <Card className={cn("w-full border-red-200 bg-red-50", className)}>
        <CardContent className="p-4 sm:p-6">
          <div className="space-y-4">
            {/* Error header with icon */}
            <div className="flex items-start gap-3 text-red-700">
              {isOffline ? (
                <WifiOff className="h-5 w-5 flex-shrink-0 mt-0.5" />
              ) : (
                <XCircle className="h-5 w-5 flex-shrink-0 mt-0.5" />
              )}
              <div className="flex-1 min-w-0">
                <p className="font-medium text-sm sm:text-base">
                  {isOffline ? 'Tidak ada koneksi internet' : 'Gagal menganalisis lokasi'}
                </p>
                <p className="text-xs sm:text-sm text-red-600 mt-1 break-words">
                  {isOffline 
                    ? 'Pastikan perangkat terhubung ke internet untuk melakukan analisis lokasi.'
                    : error || 'Terjadi kesalahan saat memproses data lokasi. Silakan coba lagi.'
                  }
                </p>
              </div>
            </div>

            {/* Action buttons */}
            <div className="flex flex-col sm:flex-row gap-2 sm:gap-3">
              {onRetry && (
                <Button 
                  onClick={onRetry}
                  variant="outline"
                  size="sm"
                  className="border-red-300 text-red-700 hover:bg-red-100 w-full sm:w-auto"
                  disabled={isOffline}
                >
                  <RefreshCw className="h-4 w-4 mr-2" />
                  Coba Lagi
                </Button>
              )}
              
              {/* Network status indicator for mobile */}
              <div className="flex items-center gap-2 text-xs text-red-600 sm:hidden">
                {isOffline ? (
                  <>
                    <WifiOff className="h-3 w-3" />
                    <span>Offline</span>
                  </>
                ) : (
                  <>
                    <Wifi className="h-3 w-3" />
                    <span>Online</span>
                  </>
                )}
              </div>
            </div>

            {/* Helpful tips for mobile users */}
            <div className="block sm:hidden bg-red-100 border border-red-200 rounded-lg p-3">
              <p className="text-xs text-red-800">
                💡 <strong>Tips:</strong> {isOffline 
                  ? 'Coba pindah ke area dengan sinyal yang lebih kuat atau gunakan WiFi.'
                  : 'Pastikan lokasi yang dipilih berada di area Surabaya.'
                }
              </p>
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!score) {
    return (
      <Card className={cn("w-full", className)}>
        <CardContent className="p-4 sm:p-6">
          <div className="text-center text-gray-500 py-6 sm:py-8">
            <div className="space-y-3">
              <div className="h-12 w-12 sm:h-16 sm:w-16 mx-auto rounded-full bg-gray-100 flex items-center justify-center">
                <CheckCircle className="h-6 w-6 sm:h-8 sm:w-8 text-gray-400" />
              </div>
              <div className="space-y-1">
                <p className="text-sm sm:text-base font-medium">Pilih lokasi di peta</p>
                <p className="text-xs sm:text-sm text-gray-400">
                  Tap pada peta untuk melihat analisis prospek bisnis
                </p>
              </div>
              
              {/* Mobile-specific instructions */}
              <div className="block sm:hidden mt-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
                <p className="text-xs text-blue-800">
                  📍 <strong>Cara menggunakan:</strong><br />
                  1. Tap lokasi di peta<br />
                  2. Pilih kategori bisnis<br />
                  3. Lihat hasil analisis
                </p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  const scoreIndicator = getScoreIndicator(score.score)
  const confidenceIndicator = getConfidenceIndicator(score.confidence)
  const ScoreIcon = scoreIndicator.icon

  return (
    <Card className={cn("w-full", className)}>
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <span>Skor Prospek Lokasi</span>
          <Badge variant="outline" className={confidenceIndicator.color}>
            Akurasi: {confidenceIndicator.label}
          </Badge>
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* Main Score Display - Enhanced for mobile */}
        <div className={cn(
          "rounded-lg border-2 p-4 sm:p-6 text-center transition-all duration-300 hover:shadow-md",
          scoreIndicator.bgColor,
          scoreIndicator.borderColor
        )}>
          <div className="flex items-center justify-center gap-2 sm:gap-3 mb-2">
            <ScoreIcon className={cn("h-6 w-6 sm:h-8 sm:w-8", scoreIndicator.textColor)} />
            <div className={cn("text-3xl sm:text-4xl font-bold", scoreIndicator.textColor)}>
              {score.score}
            </div>
          </div>
          <div className={cn("text-base sm:text-lg font-medium", scoreIndicator.textColor)}>
            {scoreIndicator.label}
          </div>
          <div className="mt-1 sm:mt-2 text-xs sm:text-sm text-gray-600">
            dari 100 poin
          </div>
          
          {/* Mobile-specific score interpretation */}
          <div className="block sm:hidden mt-3 pt-3 border-t border-gray-200">
            <p className="text-xs text-gray-600">
              {score.score >= 80 ? '🎯 Lokasi sangat direkomendasikan' :
               score.score >= 60 ? '✅ Lokasi layak dipertimbangkan' :
               score.score >= 40 ? '⚠️ Perlu strategi khusus' :
               '❌ Cari alternatif lain'}
            </p>
          </div>
        </div>

        {/* Score Bar - Enhanced for mobile */}
        <div className="space-y-2">
          <div className="flex justify-between text-xs sm:text-sm text-gray-600">
            <span>0</span>
            <span className="hidden sm:inline">25</span>
            <span>50</span>
            <span className="hidden sm:inline">75</span>
            <span>100</span>
          </div>
          <div className="relative h-3 sm:h-4 w-full rounded-full bg-gray-200 overflow-hidden">
            <div
              className={cn(
                "h-full rounded-full transition-all duration-700 ease-out",
                scoreIndicator.color
              )}
              style={{ width: `${score.score}%` }}
            />
            {/* Score indicator dot for mobile */}
            <div 
              className="absolute top-0 h-full w-1 bg-white border border-gray-400 rounded-full transform -translate-x-0.5 transition-all duration-700 ease-out sm:hidden"
              style={{ left: `${score.score}%` }}
            />
          </div>
          
          {/* Score ranges for mobile */}
          <div className="flex justify-between text-xs text-gray-500 sm:hidden">
            <span>Rendah</span>
            <span>Sedang</span>
            <span>Tinggi</span>
          </div>
        </div>

        {/* Recommendation - Enhanced for mobile */}
        <div className="rounded-lg bg-blue-50 border border-blue-200 p-3 sm:p-4">
          <h4 className="font-medium text-blue-900 mb-2 text-sm sm:text-base flex items-center gap-2">
            <CheckCircle className="h-4 w-4" />
            Rekomendasi
          </h4>
          <p className="text-xs sm:text-sm text-blue-800 leading-relaxed">
            {score.recommendation}
          </p>
          
          {/* Quick action for mobile */}
          <div className="block sm:hidden mt-3 pt-2 border-t border-blue-200">
            <p className="text-xs text-blue-700">
              💡 Swipe ke bawah untuk melihat faktor detail
            </p>
          </div>
        </div>

        {/* Confidence Indicator - Enhanced for mobile */}
        <div className="space-y-2 sm:space-y-0 sm:flex sm:items-center sm:justify-between">
          <span className="text-xs sm:text-sm text-gray-600 font-medium">
            Tingkat Kepercayaan:
          </span>
          <div className="flex items-center gap-2 sm:gap-3">
            <div className="h-2 w-20 sm:w-16 rounded-full bg-gray-200 flex-shrink-0">
              <div
                className={cn(
                  "h-2 rounded-full transition-all duration-500",
                  score.confidence >= 0.8 ? "bg-green-500" :
                  score.confidence >= 0.6 ? "bg-yellow-500" : "bg-red-500"
                )}
                style={{ width: `${score.confidence * 100}%` }}
              />
            </div>
            <div className="flex items-center gap-1">
              <span className={cn("text-xs sm:text-sm font-medium", confidenceIndicator.color)}>
                {Math.round(score.confidence * 100)}%
              </span>
              <span className={cn("text-xs", confidenceIndicator.color)}>
                ({confidenceIndicator.label})
              </span>
            </div>
          </div>
        </div>

        {/* Mobile-specific data freshness indicator */}
        <div className="block sm:hidden pt-3 border-t border-gray-200">
          <div className="flex items-center justify-between text-xs text-gray-500">
            <span>Data diperbarui: Hari ini</span>
            <span className="flex items-center gap-1">
              <div className="h-2 w-2 rounded-full bg-green-500"></div>
              Real-time
            </span>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}