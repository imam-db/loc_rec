'use client'

import React from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { BusinessRecommender } from '@/components/features/business-recommendation/business-recommender'
import { ExportResults } from '@/components/features/export/export-results'
import { useBusinessRecommendations } from '@/hooks/use-business-recommendations'
import { useToast } from '@/hooks/use-toast'
import { BusinessRecommendationRequest } from '@/types'
import { 
  Lightbulb, 
  AlertCircle,
  CheckCircle2,
  TrendingUp,
  DollarSign
} from 'lucide-react'

export default function BusinessRecommendationPage() {
  const { toast } = useToast()
  
  const {
    getRecommendations,
    isLoading,
    recommendations,
    error,
    resetRecommendations
  } = useBusinessRecommendations()

  const handleGetRecommendations = (request: BusinessRecommendationRequest) => {
    try {
      getRecommendations(request)
      
      toast({
        title: "Analisis dimulai",
        description: `Menganalisis rekomendasi usaha untuk budget ${new Intl.NumberFormat('id-ID', {
          style: 'currency',
          currency: 'IDR',
          minimumFractionDigits: 0,
        }).format(request.budget)}`,
      })
    } catch (error: any) {
      toast({
        title: "Gagal memulai analisis",
        description: error.message,
        variant: "destructive"
      })
    }
  }

  return (
    <div className="container mx-auto px-4 py-6 space-y-6">
      {/* Header */}
      <div className="text-center space-y-2">
        <h1 className="text-3xl font-bold flex items-center justify-center gap-2">
          <Lightbulb className="h-8 w-8" />
          Rekomendasi Usaha
        </h1>
        <p className="text-gray-600 max-w-2xl mx-auto">
          Dapatkan rekomendasi usaha yang tepat berdasarkan budget dan lokasi Anda. 
          Analisis komprehensif mencakup modal, ROI, dan faktor kesuksesan.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Content */}
        <div className="lg:col-span-2">
          <BusinessRecommender
            onGetRecommendations={handleGetRecommendations}
            isLoading={isLoading}
            recommendations={recommendations}
          />
        </div>

        {/* Sidebar */}
        <div className="space-y-4">
          {/* Quick Stats */}
          {recommendations && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <TrendingUp className="h-5 w-5" />
                  Ringkasan Analisis
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-1 gap-3">
                  <div className="bg-blue-50 p-3 rounded-lg">
                    <div className="text-sm text-blue-800 mb-1">Budget</div>
                    <div className="font-semibold text-blue-900">
                      {new Intl.NumberFormat('id-ID', {
                        style: 'currency',
                        currency: 'IDR',
                        minimumFractionDigits: 0,
                      }).format(recommendations.budget)}
                    </div>
                  </div>
                  
                  <div className="bg-green-50 p-3 rounded-lg">
                    <div className="text-sm text-green-800 mb-1">Kategori Budget</div>
                    <div className="font-semibold text-green-900 capitalize">
                      {recommendations.budget_category === 'low' ? 'Terbatas' :
                       recommendations.budget_category === 'medium' ? 'Menengah' : 'Besar'}
                    </div>
                  </div>
                  
                  <div className="bg-purple-50 p-3 rounded-lg">
                    <div className="text-sm text-purple-800 mb-1">Opsi Usaha</div>
                    <div className="font-semibold text-purple-900">
                      {recommendations.recommendations.length} kategori
                    </div>
                  </div>
                </div>

                {/* Top Recommendation */}
                {recommendations.recommendations.length > 0 && (
                  <div className="border-t pt-4">
                    <h4 className="font-medium mb-2">Rekomendasi Teratas:</h4>
                    <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3">
                      <div className="font-medium text-yellow-900">
                        {recommendations.recommendations[0].category_name}
                      </div>
                      <div className="text-sm text-yellow-800">
                        Suitability: {recommendations.recommendations[0].suitability_score.toFixed(0)}%
                      </div>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          )}

          {/* Export Results */}
          {recommendations && (
            <ExportResults
              data={{
                type: 'business-recommendation',
                recommendations: recommendations.recommendations,
                summary: recommendations.general_advice,
                metadata: {
                  budget: recommendations.budget,
                  budget_category: recommendations.budget_category,
                  city: recommendations.city,
                  location_specific: recommendations.location_specific
                }
              }}
              title="Rekomendasi Usaha"
            />
          )}

          {/* Error Display */}
          {error && (
            <Card className="border-red-200 bg-red-50">
              <CardContent className="p-4">
                <div className="flex items-center gap-2 text-red-800">
                  <AlertCircle className="h-4 w-4" />
                  <span className="text-sm font-medium">Error</span>
                </div>
                <p className="text-sm text-red-700 mt-1">
                  {error.message}
                </p>
                <button
                  onClick={() => resetRecommendations()}
                  className="mt-2 text-sm text-red-800 underline hover:no-underline"
                >
                  Coba Lagi
                </button>
              </CardContent>
            </Card>
          )}

          {/* Success Message */}
          {recommendations && (
            <Card className="border-green-200 bg-green-50">
              <CardContent className="p-4">
                <div className="flex items-center gap-2 text-green-800">
                  <CheckCircle2 className="h-4 w-4" />
                  <span className="text-sm font-medium">Analisis Selesai</span>
                </div>
                <p className="text-sm text-green-700 mt-1">
                  Ditemukan {recommendations.recommendations.length} rekomendasi usaha 
                  yang sesuai dengan budget Anda
                </p>
              </CardContent>
            </Card>
          )}

          {/* Info Panel */}
          <Card className="bg-blue-50 border-blue-200">
            <CardContent className="p-4">
              <div className="flex items-start gap-3">
                <DollarSign className="h-5 w-5 text-blue-600 mt-0.5" />
                <div className="text-sm text-blue-800">
                  <p className="font-medium mb-2">Tentang Rekomendasi:</p>
                  <ul className="space-y-1 text-xs">
                    <li>• Analisis berdasarkan budget dan kondisi pasar terkini</li>
                    <li>• Estimasi ROI dihitung dari data historis serupa</li>
                    <li>• Faktor lokasi mempengaruhi proyeksi pendapatan</li>
                    <li>• Pertimbangkan riset pasar lokal sebelum memutuskan</li>
                  </ul>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}