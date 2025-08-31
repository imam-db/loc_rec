"use client"

import React from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { cn } from '@/lib/utils'
import { ScoreFactor } from '@/types'
import { TrendingUp, TrendingDown, Minus, Info, RefreshCw, AlertTriangle } from 'lucide-react'
import { Button } from '@/components/ui/button'

interface FactorsListProps {
  factors: ScoreFactor[]
  loading?: boolean
  error?: string | null
  onRetry?: () => void
  className?: string
}

export function FactorsList({ factors, loading, error, onRetry, className }: FactorsListProps) {
  if (loading) {
    return (
      <Card className={cn("w-full", className)}>
        <CardHeader className="pb-3 sm:pb-6">
          <CardTitle className="flex items-center gap-2 text-sm sm:text-base">
            <div className="h-4 w-4 sm:h-5 sm:w-5 animate-spin rounded-full border-2 border-primary border-t-transparent" />
            <span className="truncate">Menganalisis Faktor...</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="flex items-start gap-3 p-3 sm:p-4 rounded-lg border animate-pulse">
                <div className="h-6 w-6 sm:h-8 sm:w-8 rounded-full bg-gray-200 flex-shrink-0" />
                <div className="flex-1 space-y-2 min-w-0">
                  <div className="h-3 sm:h-4 w-3/4 rounded bg-gray-200" />
                  <div className="h-2 sm:h-3 w-1/2 rounded bg-gray-200" />
                  <div className="h-2 sm:h-3 w-full rounded bg-gray-200" />
                </div>
                <div className="h-5 w-12 sm:h-6 sm:w-16 rounded bg-gray-200 flex-shrink-0" />
              </div>
            ))}
          </div>
          
          {/* Mobile loading indicator */}
          <div className="block sm:hidden mt-4 text-center">
            <p className="text-xs text-gray-500">Memproses faktor lokasi...</p>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (error) {
    return (
      <Card className={cn("w-full border-red-200 bg-red-50", className)}>
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-red-700 text-sm sm:text-base">
            <AlertTriangle className="h-4 w-4 sm:h-5 sm:w-5" />
            Gagal Memuat Faktor
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <p className="text-xs sm:text-sm text-red-600">
              {error || 'Tidak dapat memuat faktor analisis. Silakan coba lagi.'}
            </p>
            {onRetry && (
              <Button 
                onClick={onRetry}
                variant="outline"
                size="sm"
                className="border-red-300 text-red-700 hover:bg-red-100 w-full sm:w-auto"
              >
                <RefreshCw className="h-4 w-4 mr-2" />
                Muat Ulang Faktor
              </Button>
            )}
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!factors || factors.length === 0) {
    return (
      <Card className={cn("w-full", className)}>
        <CardHeader className="pb-3 sm:pb-6">
          <CardTitle className="text-sm sm:text-base">Faktor Analisis</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center text-gray-500 py-6 sm:py-8">
            <div className="space-y-3">
              <div className="h-12 w-12 sm:h-16 sm:w-16 mx-auto rounded-full bg-gray-100 flex items-center justify-center">
                <Info className="h-6 w-6 sm:h-8 sm:w-8 text-gray-400" />
              </div>
              <div className="space-y-1">
                <p className="text-sm sm:text-base font-medium">Belum ada data faktor</p>
                <p className="text-xs sm:text-sm text-gray-400">
                  Pilih lokasi untuk melihat faktor analisis
                </p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card className={cn("w-full", className)}>
      <CardHeader className="pb-3 sm:pb-6">
        <CardTitle className="flex items-center justify-between text-sm sm:text-base">
          <span>Faktor Analisis</span>
          <Badge variant="outline" className="text-xs">
            {factors.length} faktor
          </Badge>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          {factors.map((factor, index) => {
            const isPositive = factor.impact === 'positive'
            const isNegative = factor.impact === 'negative'
            
            return (
              <div
                key={index}
                className={cn(
                  "flex items-start gap-2 sm:gap-3 p-3 sm:p-4 rounded-lg border-2 transition-all duration-200 hover:shadow-sm active:scale-[0.98] sm:active:scale-100",
                  isPositive && "bg-green-50 border-green-200 hover:bg-green-100",
                  isNegative && "bg-red-50 border-red-200 hover:bg-red-100",
                  !isPositive && !isNegative && "bg-gray-50 border-gray-200 hover:bg-gray-100"
                )}
              >
                <div className={cn(
                  "flex-shrink-0 p-1.5 sm:p-2 rounded-full",
                  isPositive && "bg-green-100",
                  isNegative && "bg-red-100",
                  !isPositive && !isNegative && "bg-gray-100"
                )}>
                  {isPositive && <TrendingUp className="h-3 w-3 sm:h-4 sm:w-4 text-green-600" />}
                  {isNegative && <TrendingDown className="h-3 w-3 sm:h-4 sm:w-4 text-red-600" />}
                  {!isPositive && !isNegative && <Minus className="h-3 w-3 sm:h-4 sm:w-4 text-gray-600" />}
                </div>

                <div className="flex-1 min-w-0">
                  <div className="flex items-start justify-between gap-2 mb-1 sm:mb-2">
                    <h4 className="font-medium text-gray-900 text-xs sm:text-sm leading-tight">
                      {factor.name}
                    </h4>
                    <Badge 
                      variant={isPositive ? 'default' : isNegative ? 'destructive' : 'secondary'}
                      className="text-xs flex-shrink-0 px-1.5 py-0.5 sm:px-2.5"
                    >
                      {factor.score}/10
                    </Badge>
                  </div>
                  
                  <div className="space-y-1">
                    <p className="text-xs sm:text-sm font-medium text-gray-700">
                      {factor.value}
                    </p>
                    <p className="text-xs text-gray-600 leading-relaxed">
                      {factor.description}
                    </p>
                  </div>

                  {/* Mobile-specific impact indicator */}
                  <div className="block sm:hidden mt-2 pt-2 border-t border-gray-200">
                    <div className="flex items-center gap-1 text-xs">
                      <span className={cn(
                        "font-medium",
                        isPositive && "text-green-700",
                        isNegative && "text-red-700",
                        !isPositive && !isNegative && "text-gray-700"
                      )}>
                        {isPositive ? '✅ Mendukung' : isNegative ? '⚠️ Perhatian' : 'ℹ️ Netral'}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            )
          })}
        </div>

        {/* Summary for mobile users */}
        <div className="block sm:hidden mt-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
          <div className="text-xs text-blue-800">
            <p className="font-medium mb-1">📊 Ringkasan Faktor:</p>
            <div className="flex justify-between">
              <span>Positif: {factors.filter(f => f.impact === 'positive').length}</span>
              <span>Negatif: {factors.filter(f => f.impact === 'negative').length}</span>
              <span>Netral: {factors.filter(f => f.impact === 'neutral').length}</span>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}