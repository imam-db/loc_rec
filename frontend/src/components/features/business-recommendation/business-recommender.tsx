'use client'

import React, { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { 
  Lightbulb, 
  DollarSign, 
  AlertTriangle,
  CheckCircle2,
  Clock,
  Target,
  MapPin,
  Zap
} from 'lucide-react'
import { BusinessRecommendation, BusinessRecommendationRequest } from '@/types'

interface BusinessRecommenderProps {
  onGetRecommendations: (request: BusinessRecommendationRequest) => void
  isLoading: boolean
  recommendations?: {
    budget: number
    budget_category: 'low' | 'medium' | 'high'
    city: string
    location_specific: boolean
    recommendations: BusinessRecommendation[]
    general_advice: string
  }
}

export function BusinessRecommender({ 
  onGetRecommendations, 
  isLoading, 
  recommendations 
}: BusinessRecommenderProps) {
  const [budget, setBudget] = useState('')
  const [city, setCity] = useState('surabaya')
  const [useLocation, setUseLocation] = useState(false)
  const [lat, setLat] = useState('')
  const [lon, setLon] = useState('')

  const cities = [
    { value: 'surabaya', label: 'Surabaya' },
    { value: 'jakarta', label: 'Jakarta' },
    { value: 'bandung', label: 'Bandung' },
  ]

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('id-ID', {
      style: 'currency',
      currency: 'IDR',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(amount)
  }

  const handleGetRecommendations = () => {
    const budgetAmount = parseInt(budget.replace(/\D/g, ''))
    
    if (!budgetAmount || budgetAmount < 10_000_000) {
      alert('Budget minimum adalah Rp 10.000.000')
      return
    }

    const request: BusinessRecommendationRequest = {
      budget: budgetAmount,
      city,
      lat: useLocation && lat ? parseFloat(lat) : undefined,
      lon: useLocation && lon ? parseFloat(lon) : undefined,
    }

    onGetRecommendations(request)
  }

  const handleBudgetChange = (value: string) => {
    // Remove non-digits and format
    const numericValue = value.replace(/\D/g, '')
    if (numericValue) {
      const formatted = parseInt(numericValue).toLocaleString('id-ID')
      setBudget(formatted)
    } else {
      setBudget('')
    }
  }

  const getBudgetCategoryInfo = (category: string) => {
    switch (category) {
      case 'low':
        return { label: 'Budget Terbatas', color: 'bg-red-100 text-red-800', icon: '💰' }
      case 'medium':
        return { label: 'Budget Menengah', color: 'bg-yellow-100 text-yellow-800', icon: '💵' }
      case 'high':
        return { label: 'Budget Besar', color: 'bg-green-100 text-green-800', icon: '💎' }
      default:
        return { label: 'Budget', color: 'bg-gray-100 text-gray-800', icon: '💰' }
    }
  }



  const getSuitabilityBadge = (score: number) => {
    if (score >= 80) return { variant: 'default' as const, label: 'Sangat Cocok' }
    if (score >= 60) return { variant: 'secondary' as const, label: 'Cukup Cocok' }
    return { variant: 'destructive' as const, label: 'Kurang Cocok' }
  }

  return (
    <div className="space-y-6">
      {/* Input Form */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Lightbulb className="h-5 w-5" />
            Rekomendasi Usaha Berdasarkan Budget
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Budget Input */}
          <div className="space-y-2">
            <label className="text-sm font-medium">Budget yang Tersedia</label>
            <div className="relative">
              <span className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-500">
                Rp
              </span>
              <Input
                placeholder="50.000.000"
                value={budget}
                onChange={(e) => handleBudgetChange(e.target.value)}
                className="pl-10"
                disabled={isLoading}
              />
            </div>
            <p className="text-xs text-gray-500">
              Minimum Rp 10.000.000 - Maksimum Rp 1.000.000.000
            </p>
          </div>

          {/* City Selection */}
          <div className="space-y-2">
            <label className="text-sm font-medium">Kota Target</label>
            <Select value={city} onValueChange={setCity} disabled={isLoading}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {cities.map((c) => (
                  <SelectItem key={c.value} value={c.value}>
                    {c.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {/* Location-Specific Analysis */}
          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <input
                type="checkbox"
                id="useLocation"
                checked={useLocation}
                onChange={(e) => setUseLocation(e.target.checked)}
                disabled={isLoading}
                className="rounded"
              />
              <label htmlFor="useLocation" className="text-sm font-medium">
                Analisis berdasarkan lokasi spesifik
              </label>
            </div>

            {useLocation && (
              <div className="grid grid-cols-2 gap-2 pl-6">
                <Input
                  placeholder="Latitude"
                  type="number"
                  step="any"
                  value={lat}
                  onChange={(e) => setLat(e.target.value)}
                  disabled={isLoading}
                />
                <Input
                  placeholder="Longitude"
                  type="number"
                  step="any"
                  value={lon}
                  onChange={(e) => setLon(e.target.value)}
                  disabled={isLoading}
                />
              </div>
            )}
          </div>

          {/* Action Button */}
          <Button
            onClick={handleGetRecommendations}
            disabled={isLoading || !budget}
            size="lg"
            className="w-full"
          >
            {isLoading ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Menganalisis...
              </>
            ) : (
              <>
                <Zap className="h-4 w-4 mr-2" />
                Dapatkan Rekomendasi
              </>
            )}
          </Button>
        </CardContent>
      </Card>

      {/* Results */}
      {recommendations && (
        <div className="space-y-6">
          {/* Budget Analysis */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <span className="flex items-center gap-2">
                  <DollarSign className="h-5 w-5" />
                  Analisis Budget
                </span>
                <Badge className={getBudgetCategoryInfo(recommendations.budget_category).color}>
                  {getBudgetCategoryInfo(recommendations.budget_category).icon}{' '}
                  {getBudgetCategoryInfo(recommendations.budget_category).label}
                </Badge>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                <div className="text-center p-4 bg-blue-50 rounded-lg">
                  <div className="text-lg font-bold text-blue-600">
                    {formatCurrency(recommendations.budget)}
                  </div>
                  <div className="text-sm text-blue-800">Total Budget</div>
                </div>
                
                <div className="text-center p-4 bg-green-50 rounded-lg">
                  <div className="text-lg font-bold text-green-600">
                    {recommendations.city.charAt(0).toUpperCase() + recommendations.city.slice(1)}
                  </div>
                  <div className="text-sm text-green-800">Kota Target</div>
                </div>
                
                <div className="text-center p-4 bg-purple-50 rounded-lg">
                  <div className="text-lg font-bold text-purple-600">
                    {recommendations.recommendations.length}
                  </div>
                  <div className="text-sm text-purple-800">Opsi Usaha</div>
                </div>
              </div>

              <div className="bg-gray-50 border rounded-lg p-4">
                <h4 className="font-medium mb-2">Saran Umum:</h4>
                <p className="text-sm text-gray-700">{recommendations.general_advice}</p>
              </div>
            </CardContent>
          </Card>

          {/* Business Recommendations */}
          <div className="space-y-4">
            <h3 className="text-lg font-semibold">Rekomendasi Usaha</h3>
            
            {recommendations.recommendations.map((rec, index) => {
              const suitabilityBadge = getSuitabilityBadge(rec.suitability_score)
              
              return (
                <Card key={rec.category} className="overflow-hidden">
                  <CardHeader className="pb-3">
                    <div className="flex items-center justify-between">
                      <CardTitle className="text-lg flex items-center gap-2">
                        <div className="w-8 h-8 bg-blue-500 text-white rounded-full flex items-center justify-center text-sm font-medium">
                          {index + 1}
                        </div>
                        {rec.category_name}
                      </CardTitle>
                      <Badge variant={suitabilityBadge.variant}>
                        {suitabilityBadge.label} ({rec.suitability_score.toFixed(0)}%)
                      </Badge>
                    </div>
                  </CardHeader>
                  
                  <CardContent className="space-y-4">
                    {/* Financial Overview */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                      <div className="bg-blue-50 p-3 rounded-lg">
                        <div className="text-sm text-blue-800 mb-1">Modal Awal</div>
                        <div className="font-semibold text-blue-900">
                          {formatCurrency(rec.estimated_startup_cost)}
                        </div>
                      </div>
                      
                      <div className="bg-green-50 p-3 rounded-lg">
                        <div className="text-sm text-green-800 mb-1">Pendapatan/Bulan</div>
                        <div className="font-semibold text-green-900">
                          {formatCurrency(rec.estimated_monthly_revenue)}
                        </div>
                      </div>
                      
                      <div className="bg-purple-50 p-3 rounded-lg">
                        <div className="text-sm text-purple-800 mb-1">ROI</div>
                        <div className="font-semibold text-purple-900 flex items-center gap-1">
                          <Clock className="h-4 w-4" />
                          {rec.roi_months} bulan
                        </div>
                      </div>
                    </div>

                    {/* Market Demand */}
                    <div className="flex items-center gap-2">
                      <Target className="h-4 w-4 text-gray-600" />
                      <span className="text-sm font-medium">Permintaan Pasar:</span>
                      <Badge variant={rec.market_demand === 'high' ? 'default' : 'secondary'}>
                        {rec.market_demand === 'high' ? 'Tinggi' : 
                         rec.market_demand === 'medium' ? 'Sedang' : 'Rendah'}
                      </Badge>
                    </div>

                    {/* Success Factors */}
                    <div>
                      <h5 className="font-medium text-green-700 mb-2 flex items-center gap-1">
                        <CheckCircle2 className="h-4 w-4" />
                        Faktor Kesuksesan
                      </h5>
                      <ul className="text-sm space-y-1">
                        {rec.success_factors.map((factor, idx) => (
                          <li key={idx} className="flex items-start gap-2">
                            <span className="text-green-600 mt-1">•</span>
                            <span>{factor}</span>
                          </li>
                        ))}
                      </ul>
                    </div>

                    {/* Risks */}
                    <div>
                      <h5 className="font-medium text-red-700 mb-2 flex items-center gap-1">
                        <AlertTriangle className="h-4 w-4" />
                        Risiko yang Perlu Diperhatikan
                      </h5>
                      <ul className="text-sm space-y-1">
                        {rec.risks.map((risk, idx) => (
                          <li key={idx} className="flex items-start gap-2">
                            <span className="text-red-600 mt-1">•</span>
                            <span>{risk}</span>
                          </li>
                        ))}
                      </ul>
                    </div>

                    {/* Location Requirements */}
                    <div className="bg-gray-50 border rounded-lg p-3">
                      <h5 className="font-medium mb-2 flex items-center gap-1">
                        <MapPin className="h-4 w-4" />
                        Persyaratan Lokasi
                      </h5>
                      <p className="text-sm text-gray-700">{rec.location_requirements}</p>
                    </div>
                  </CardContent>
                </Card>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}