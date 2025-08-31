"use client"

import React from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { cn } from '@/lib/utils'
import { LocationScore } from '@/types'
import { 
  Lightbulb, 
  TrendingUp, 
  AlertTriangle, 
  CheckCircle2, 
  Target,
  MapPin,
  Clock,
  DollarSign,
  RefreshCw,
  XCircle
} from 'lucide-react'
import { Button } from '@/components/ui/button'

interface RecommendationPanelProps {
  score?: LocationScore
  loading?: boolean
  error?: string | null
  onRetry?: () => void
  className?: string
}

// Helper function to generate actionable recommendations based on score and factors
const generateActionableRecommendations = (score: LocationScore) => {
  const recommendations: Array<{
    type: 'opportunity' | 'caution' | 'action' | 'timing'
    icon: React.ComponentType<any>
    title: string
    description: string
    priority: 'high' | 'medium' | 'low'
  }> = []

  // Analyze factors to generate specific recommendations
  // const positiveFactors = score.factors.filter(f => f.impact === 'positive')
  // const negativeFactors = score.factors.filter(f => f.impact === 'negative')

  // High score recommendations
  if (score.score >= 80) {
    recommendations.push({
      type: 'opportunity',
      icon: CheckCircle2,
      title: 'Lokasi Sangat Prospektif',
      description: 'Lokasi ini memiliki potensi tinggi. Pertimbangkan untuk segera mengamankan lokasi sebelum pesaing.',
      priority: 'high'
    })
  }

  // Medium score recommendations
  if (score.score >= 60 && score.score < 80) {
    recommendations.push({
      type: 'action',
      icon: Target,
      title: 'Optimasi Strategi Diperlukan',
      description: 'Lokasi memiliki potensi baik, namun perlu strategi khusus untuk memaksimalkan peluang.',
      priority: 'medium'
    })
  }

  // Low score recommendations
  if (score.score < 60) {
    recommendations.push({
      type: 'caution',
      icon: AlertTriangle,
      title: 'Pertimbangkan Alternatif Lain',
      description: 'Skor rendah menunjukkan risiko tinggi. Evaluasi ulang atau cari lokasi alternatif.',
      priority: 'high'
    })
  }

  // Factor-specific recommendations
  const populationFactor = score.factors.find(f => 
    f.name.toLowerCase().includes('population') || 
    f.name.toLowerCase().includes('kepadatan') ||
    f.name.toLowerCase().includes('density')
  )
  
  if (populationFactor && populationFactor.impact === 'positive') {
    recommendations.push({
      type: 'opportunity',
      icon: TrendingUp,
      title: 'Manfaatkan Kepadatan Tinggi',
      description: 'Area dengan kepadatan penduduk tinggi. Fokus pada produk/layanan volume tinggi.',
      priority: 'medium'
    })
  }

  const competitorFactor = score.factors.find(f => 
    f.name.toLowerCase().includes('competitor') || 
    f.name.toLowerCase().includes('pesaing')
  )
  
  if (competitorFactor && competitorFactor.impact === 'negative') {
    recommendations.push({
      type: 'action',
      icon: Target,
      title: 'Strategi Diferensiasi',
      description: 'Tingkat kompetisi tinggi. Fokus pada diferensiasi produk dan layanan unik.',
      priority: 'high'
    })
  }

  // Timing recommendations based on confidence
  if (score.confidence < 0.7) {
    recommendations.push({
      type: 'timing',
      icon: Clock,
      title: 'Lakukan Riset Tambahan',
      description: 'Tingkat kepercayaan data masih rendah. Pertimbangkan survei lapangan tambahan.',
      priority: 'medium'
    })
  }

  // Investment recommendations
  recommendations.push({
    type: 'action',
    icon: DollarSign,
    title: 'Pertimbangan Investasi',
    description: score.score >= 70 
      ? 'Lokasi layak untuk investasi dengan budget standar hingga premium.'
      : 'Mulai dengan investasi minimal untuk menguji pasar terlebih dahulu.',
    priority: score.score >= 70 ? 'medium' : 'high'
  })

  return recommendations.slice(0, 4) // Limit to 4 most relevant recommendations
}

// Helper function to get recommendation type styling
const getRecommendationStyling = (type: string) => {
  const baseStyles = "flex items-start gap-3 p-4 rounded-lg border-2 transition-all duration-200"
  
  switch (type) {
    case 'opportunity':
      return {
        container: cn(baseStyles, "bg-green-50 border-green-200 hover:bg-green-100"),
        icon: "text-green-600 bg-green-100",
        title: "text-green-900",
        description: "text-green-800"
      }
    case 'caution':
      return {
        container: cn(baseStyles, "bg-red-50 border-red-200 hover:bg-red-100"),
        icon: "text-red-600 bg-red-100",
        title: "text-red-900",
        description: "text-red-800"
      }
    case 'action':
      return {
        container: cn(baseStyles, "bg-blue-50 border-blue-200 hover:bg-blue-100"),
        icon: "text-blue-600 bg-blue-100",
        title: "text-blue-900",
        description: "text-blue-800"
      }
    case 'timing':
      return {
        container: cn(baseStyles, "bg-yellow-50 border-yellow-200 hover:bg-yellow-100"),
        icon: "text-yellow-600 bg-yellow-100",
        title: "text-yellow-900",
        description: "text-yellow-800"
      }
    default:
      return {
        container: cn(baseStyles, "bg-gray-50 border-gray-200 hover:bg-gray-100"),
        icon: "text-gray-600 bg-gray-100",
        title: "text-gray-900",
        description: "text-gray-800"
      }
  }
}

export function RecommendationPanel({ score, loading, error, onRetry, className }: RecommendationPanelProps) {
  if (loading) {
    return (
      <Card className={cn("w-full", className)}>
        <CardHeader className="pb-3 sm:pb-6">
          <CardTitle className="flex items-center gap-2 text-sm sm:text-base">
            <div className="h-4 w-4 sm:h-5 sm:w-5 animate-spin rounded-full border-2 border-primary border-t-transparent" />
            <span className="truncate">Menyiapkan Rekomendasi...</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3 sm:space-y-4">
            {/* Main recommendation skeleton */}
            <div className="p-3 sm:p-4 bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200 rounded-lg animate-pulse">
              <div className="h-4 w-1/3 bg-blue-200 rounded mb-2"></div>
              <div className="space-y-2">
                <div className="h-3 w-full bg-blue-200 rounded"></div>
                <div className="h-3 w-3/4 bg-blue-200 rounded"></div>
              </div>
            </div>

            {/* Recommendation items skeleton */}
            {[1, 2, 3].map((i) => (
              <div key={i} className="flex items-start gap-2 sm:gap-3 p-3 sm:p-4 rounded-lg border animate-pulse">
                <div className="h-6 w-6 sm:h-8 sm:w-8 rounded-full bg-gray-200 flex-shrink-0" />
                <div className="flex-1 space-y-2 min-w-0">
                  <div className="flex items-start justify-between gap-2">
                    <div className="h-3 sm:h-4 w-2/3 bg-gray-200 rounded" />
                    <div className="h-5 w-12 bg-gray-200 rounded flex-shrink-0" />
                  </div>
                  <div className="h-2 sm:h-3 w-full bg-gray-200 rounded" />
                  <div className="h-2 sm:h-3 w-3/4 bg-gray-200 rounded" />
                </div>
              </div>
            ))}
          </div>

          {/* Mobile loading message */}
          <div className="block sm:hidden mt-4 text-center">
            <p className="text-xs text-gray-500">Menganalisis strategi terbaik...</p>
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
            <XCircle className="h-4 w-4 sm:h-5 sm:w-5" />
            Gagal Memuat Rekomendasi
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <p className="text-xs sm:text-sm text-red-600">
              {error || 'Tidak dapat memuat rekomendasi strategis. Silakan coba lagi.'}
            </p>
            {onRetry && (
              <Button 
                onClick={onRetry}
                variant="outline"
                size="sm"
                className="border-red-300 text-red-700 hover:bg-red-100 w-full sm:w-auto"
              >
                <RefreshCw className="h-4 w-4 mr-2" />
                Muat Ulang Rekomendasi
              </Button>
            )}
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!score) {
    return (
      <Card className={cn("w-full", className)}>
        <CardHeader className="pb-3 sm:pb-6">
          <CardTitle className="flex items-center gap-2 text-sm sm:text-base">
            <Lightbulb className="h-4 w-4 sm:h-5 sm:w-5 text-yellow-600" />
            Rekomendasi Strategis
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center text-gray-500 py-6 sm:py-8">
            <div className="space-y-3">
              <div className="h-12 w-12 sm:h-16 sm:w-16 mx-auto rounded-full bg-gray-100 flex items-center justify-center">
                <MapPin className="h-6 w-6 sm:h-8 sm:w-8 text-gray-400" />
              </div>
              <div className="space-y-1">
                <p className="text-sm sm:text-base font-medium">Pilih lokasi di peta</p>
                <p className="text-xs sm:text-sm text-gray-400">
                  Dapatkan rekomendasi strategis untuk bisnis Anda
                </p>
              </div>
              
              {/* Mobile-specific guidance */}
              <div className="block sm:hidden mt-4 p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
                <p className="text-xs text-yellow-800">
                  💡 <strong>Tips:</strong> Pilih beberapa lokasi untuk perbandingan yang lebih baik
                </p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  const recommendations = generateActionableRecommendations(score)

  return (
    <Card className={cn("w-full", className)}>
      <CardHeader className="pb-3 sm:pb-6">
        <CardTitle className="flex items-center justify-between text-sm sm:text-base">
          <div className="flex items-center gap-2">
            <Lightbulb className="h-4 w-4 sm:h-5 sm:w-5 text-yellow-600" />
            <span>Rekomendasi Strategis</span>
          </div>
          <Badge variant="outline" className="text-xs">
            {recommendations.length} saran
          </Badge>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-3 sm:space-y-4">
          {/* Main Recommendation - Enhanced for mobile */}
          <div className="p-3 sm:p-4 bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200 rounded-lg">
            <h4 className="font-semibold text-blue-900 mb-2 text-sm sm:text-base flex items-center gap-2">
              <CheckCircle2 className="h-4 w-4" />
              Rekomendasi Utama
            </h4>
            <p className="text-blue-800 text-xs sm:text-sm leading-relaxed">
              {score.recommendation}
            </p>
            
            {/* Mobile-specific quick action */}
            <div className="block sm:hidden mt-3 pt-2 border-t border-blue-200">
              <p className="text-xs text-blue-700">
                📋 Scroll ke bawah untuk strategi detail
              </p>
            </div>
          </div>

          {/* Actionable Recommendations - Enhanced for mobile */}
          <div className="space-y-2 sm:space-y-3">
            {recommendations.map((rec, index) => {
              const styling = getRecommendationStyling(rec.type)
              const RecIcon = rec.icon

              return (
                <div key={index} className={cn(styling.container, "active:scale-[0.98] sm:active:scale-100")}>
                  <div className={cn("flex-shrink-0 p-1.5 sm:p-2 rounded-full", styling.icon)}>
                    <RecIcon className="h-3 w-3 sm:h-4 sm:w-4" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-2 mb-1">
                      <h5 className={cn("font-medium text-xs sm:text-sm", styling.title)}>
                        {rec.title}
                      </h5>
                      <Badge 
                        variant={rec.priority === 'high' ? 'destructive' : rec.priority === 'medium' ? 'default' : 'secondary'}
                        className="text-xs flex-shrink-0 px-1.5 py-0.5 sm:px-2.5"
                      >
                        {rec.priority === 'high' ? 'Prioritas' : rec.priority === 'medium' ? 'Penting' : 'Info'}
                      </Badge>
                    </div>
                    <p className={cn("text-xs leading-relaxed", styling.description)}>
                      {rec.description}
                    </p>

                    {/* Mobile-specific priority indicator */}
                    <div className="block sm:hidden mt-2 pt-1 border-t border-gray-200">
                      <div className="flex items-center gap-1 text-xs">
                        <span className={cn(
                          "font-medium",
                          rec.priority === 'high' && "text-red-700",
                          rec.priority === 'medium' && "text-blue-700",
                          rec.priority === 'low' && "text-gray-700"
                        )}>
                          {rec.priority === 'high' ? '🔥 Segera' : 
                           rec.priority === 'medium' ? '⭐ Penting' : 
                           '💡 Pertimbangkan'}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              )
            })}
          </div>

          {/* Next Steps - Enhanced for mobile */}
          <div className="mt-4 sm:mt-6 p-3 sm:p-4 bg-gray-50 border border-gray-200 rounded-lg">
            <h4 className="font-medium text-gray-900 mb-2 text-sm sm:text-base flex items-center gap-2">
              <Target className="h-4 w-4" />
              Langkah Selanjutnya
            </h4>
            <ul className="text-xs sm:text-sm text-gray-700 space-y-1 sm:space-y-1.5">
              <li className="flex items-start gap-2">
                <span className="text-blue-600 font-bold">1.</span>
                <span>Lakukan survei lapangan untuk validasi data</span>
              </li>
              <li className="flex items-start gap-2">
                <span className="text-blue-600 font-bold">2.</span>
                <span>Analisis kompetitor terdekat secara detail</span>
              </li>
              <li className="flex items-start gap-2">
                <span className="text-blue-600 font-bold">3.</span>
                <span>Hitung proyeksi ROI berdasarkan skor lokasi</span>
              </li>
              <li className="flex items-start gap-2">
                <span className="text-blue-600 font-bold">4.</span>
                <span>Pertimbangkan faktor musiman dan tren pasar</span>
              </li>
            </ul>

            {/* Mobile-specific action reminder */}
            <div className="block sm:hidden mt-3 pt-2 border-t border-gray-300">
              <p className="text-xs text-gray-600">
                💾 <strong>Tip:</strong> Screenshot hasil ini untuk referensi saat survei lapangan
              </p>
            </div>
          </div>

          {/* Mobile-specific summary card */}
          <div className="block sm:hidden mt-4 p-3 bg-gradient-to-r from-green-50 to-blue-50 border border-green-200 rounded-lg">
            <div className="text-xs text-green-800">
              <p className="font-medium mb-2 flex items-center gap-1">
                📊 Ringkasan Analisis
              </p>
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div>
                  <span className="font-medium">Skor:</span> {score.score}/100
                </div>
                <div>
                  <span className="font-medium">Akurasi:</span> {Math.round(score.confidence * 100)}%
                </div>
                <div className="col-span-2">
                  <span className="font-medium">Status:</span> {
                    score.score >= 80 ? '🎯 Sangat Direkomendasikan' :
                    score.score >= 60 ? '✅ Layak Dipertimbangkan' :
                    score.score >= 40 ? '⚠️ Perlu Strategi Khusus' :
                    '❌ Cari Alternatif Lain'
                  }
                </div>
              </div>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}