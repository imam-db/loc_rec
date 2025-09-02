'use client'

import React, { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { 
  Building2, 
  MapPin, 
  Settings, 
  Play, 
  AlertCircle,
  TrendingUp,
  Target
} from 'lucide-react'
import { MultiBranchRequest, BranchLocation, MultiBranchResponse } from '@/types'

interface MultiBranchPlannerProps {
  onOptimize: (request: MultiBranchRequest) => void
  isOptimizing: boolean
  results?: MultiBranchResponse
}

export function MultiBranchPlanner({ 
  onOptimize, 
  isOptimizing, 
  results 
}: MultiBranchPlannerProps) {
  const [branchCount, setBranchCount] = useState(3)
  const [category, setCategory] = useState('coffee_shop')
  const [city, setCity] = useState('surabaya')
  const [minDistance, setMinDistance] = useState(1.5)
  const [minScore, setMinScore] = useState(60)

  const businessCategories = [
    { value: 'coffee_shop', label: 'Kedai Kopi' },
    { value: 'restaurant', label: 'Restoran' },
    { value: 'laundry', label: 'Laundry' },
    { value: 'barbershop', label: 'Barbershop' },
    { value: 'fried_chicken', label: 'Ayam Goreng' },
  ]

  const cities = [
    { value: 'surabaya', label: 'Surabaya' },
    { value: 'jakarta', label: 'Jakarta' },
    { value: 'bandung', label: 'Bandung' },
  ]

  const handleOptimize = () => {
    const request: MultiBranchRequest = {
      branch_count: branchCount,
      category,
      city,
      min_distance_km: minDistance,
      min_score_threshold: minScore
    }
    onOptimize(request)
  }



  const getScoreBadgeVariant = (score: number) => {
    if (score >= 80) return 'default'
    if (score >= 60) return 'secondary'
    return 'destructive'
  }

  return (
    <div className="space-y-6">
      {/* Configuration Panel */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Building2 className="h-5 w-5" />
            Perencanaan Multi-Cabang
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Basic Configuration */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <label className="text-sm font-medium">Jumlah Cabang</label>
              <Input
                type="number"
                min="2"
                max="20"
                value={branchCount}
                onChange={(e) => setBranchCount(parseInt(e.target.value) || 2)}
                disabled={isOptimizing}
              />
              <p className="text-xs text-gray-500">2-20 cabang</p>
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium">Kategori Usaha</label>
              <Select value={category} onValueChange={setCategory} disabled={isOptimizing}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {businessCategories.map((cat) => (
                    <SelectItem key={cat.value} value={cat.value}>
                      {cat.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium">Kota</label>
              <Select value={city} onValueChange={setCity} disabled={isOptimizing}>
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

            <div className="space-y-2">
              <label className="text-sm font-medium">Jarak Minimum (km)</label>
              <Input
                type="number"
                min="0.5"
                max="10"
                step="0.1"
                value={minDistance}
                onChange={(e) => setMinDistance(parseFloat(e.target.value) || 1.5)}
                disabled={isOptimizing}
              />
              <p className="text-xs text-gray-500">Jarak minimum antar cabang</p>
            </div>
          </div>

          {/* Advanced Configuration */}
          <div className="border-t pt-4">
            <div className="flex items-center gap-2 mb-3">
              <Settings className="h-4 w-4" />
              <span className="text-sm font-medium">Pengaturan Lanjutan</span>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <label className="text-sm font-medium">Skor Minimum</label>
                <Input
                  type="number"
                  min="0"
                  max="100"
                  value={minScore}
                  onChange={(e) => setMinScore(parseInt(e.target.value) || 60)}
                  disabled={isOptimizing}
                />
                <p className="text-xs text-gray-500">Hanya lokasi dengan skor ≥ nilai ini</p>
              </div>
            </div>
          </div>

          {/* Action Button */}
          <div className="flex justify-center pt-4">
            <Button
              onClick={handleOptimize}
              disabled={isOptimizing || branchCount < 2}
              size="lg"
              className="min-w-48"
            >
              {isOptimizing ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  Mengoptimalkan...
                </>
              ) : (
                <>
                  <Play className="h-4 w-4 mr-2" />
                  Mulai Optimasi
                </>
              )}
            </Button>
          </div>

          {/* Info Panel */}
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <div className="flex items-start gap-3">
              <AlertCircle className="h-5 w-5 text-blue-600 mt-0.5" />
              <div className="text-sm text-blue-800">
                <p className="font-medium mb-2">Cara Kerja Optimasi Multi-Cabang:</p>
                <ul className="space-y-1 text-xs">
                  <li>• Algoritma mencari lokasi dengan skor tertinggi</li>
                  <li>• Memastikan jarak minimum antar cabang untuk menghindari kanibalisasi</li>
                  <li>• Mempertimbangkan coverage area dan potensi pasar</li>
                  <li>• Memberikan rekomendasi berdasarkan analisis komprehensif</li>
                </ul>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Results Panel */}
      {results && results.recommended_branches && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span className="flex items-center gap-2">
                <Target className="h-5 w-5" />
                Hasil Optimasi
              </span>
              <Badge variant="outline">
                {results.recommended_branches.length} cabang direkomendasikan
              </Badge>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* Summary Stats */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="text-center p-4 bg-blue-50 rounded-lg">
                <div className="text-2xl font-bold text-blue-600">
                  {results.recommended_branches?.length || 0}
                </div>
                <div className="text-sm text-blue-800">Cabang Optimal</div>
              </div>
              
              <div className="text-center p-4 bg-green-50 rounded-lg">
                <div className="text-2xl font-bold text-green-600">
                  {results.total_coverage_score?.toFixed(1) || '0.0'}
                </div>
                <div className="text-sm text-green-800">Skor Rata-rata</div>
              </div>
              
              <div className="text-center p-4 bg-purple-50 rounded-lg">
                <div className="text-2xl font-bold text-purple-600">
                  {results.constraints_applied?.min_distance_km || 1.5}km
                </div>
                <div className="text-sm text-purple-800">Jarak Minimum</div>
              </div>
            </div>

            {/* Optimization Summary */}
            <div className="bg-gray-50 border rounded-lg p-4">
              <h4 className="font-medium mb-2 flex items-center gap-2">
                <TrendingUp className="h-4 w-4" />
                Ringkasan Optimasi
              </h4>
              <p className="text-sm text-gray-700">{results.optimization_summary || 'Tidak ada ringkasan tersedia'}</p>
            </div>

            {/* Branch List */}
            {results.recommended_branches && results.recommended_branches.length > 0 && (
              <div className="space-y-4">
                <h4 className="font-medium">Lokasi Cabang yang Direkomendasikan:</h4>
                
                {/* Mobile View */}
                <div className="block md:hidden space-y-3">
                  {results.recommended_branches.map((branch: BranchLocation) => (
                  <Card key={branch.branch_number} className="border-l-4 border-l-blue-500">
                    <CardContent className="p-4">
                      <div className="flex items-center justify-between mb-2">
                        <div className="flex items-center gap-2">
                          <div className="w-6 h-6 bg-blue-500 text-white rounded-full flex items-center justify-center text-xs font-medium">
                            {branch.branch_number}
                          </div>
                          <span className="font-medium">{branch.area_name}</span>
                        </div>
                        <Badge variant={getScoreBadgeVariant(branch.score)}>
                          {branch.score.toFixed(1)}
                        </Badge>
                      </div>
                      
                      <div className="text-sm text-gray-600 mb-2">
                        <MapPin className="h-3 w-3 inline mr-1" />
                        {branch.lat.toFixed(4)}, {branch.lon.toFixed(4)}
                      </div>
                      
                      <p className="text-sm text-gray-700 mb-2">{branch.reasoning}</p>
                      
                      {branch.distance_to_nearest && (
                        <div className="text-xs text-gray-500">
                          Jarak ke cabang terdekat: {branch.distance_to_nearest.toFixed(1)}km
                        </div>
                      )}
                    </CardContent>
                  </Card>
                  ))}
                </div>

                {/* Desktop View */}
                <div className="hidden md:block">
                  <Card>
                    <CardContent className="p-0">
                      <div className="overflow-x-auto">
                        <table className="w-full">
                          <thead>
                            <tr className="border-b bg-gray-50">
                              <th className="text-left p-4 font-medium">Cabang</th>
                              <th className="text-center p-4 font-medium">Skor</th>
                              <th className="text-left p-4 font-medium">Lokasi</th>
                              <th className="text-left p-4 font-medium">Alasan</th>
                              <th className="text-center p-4 font-medium">Jarak</th>
                            </tr>
                          </thead>
                          <tbody>
                            {results.recommended_branches.map((branch: BranchLocation) => (
                            <tr key={branch.branch_number} className="border-b hover:bg-gray-50">
                              <td className="p-4">
                                <div className="flex items-center gap-2">
                                  <div className="w-8 h-8 bg-blue-500 text-white rounded-full flex items-center justify-center text-sm font-medium">
                                    {branch.branch_number}
                                  </div>
                                  <span className="font-medium">{branch.area_name}</span>
                                </div>
                              </td>
                              
                              <td className="p-4 text-center">
                                <Badge variant={getScoreBadgeVariant(branch.score)}>
                                  {branch.score.toFixed(1)}
                                </Badge>
                              </td>
                              
                              <td className="p-4">
                                <div className="text-sm">
                                  <div className="font-mono">
                                    {branch.lat.toFixed(4)}, {branch.lon.toFixed(4)}
                                  </div>
                                  <div className="text-gray-500 text-xs">
                                    Confidence: {Math.round(branch.confidence * 100)}%
                                  </div>
                                </div>
                              </td>
                              
                              <td className="p-4">
                                <p className="text-sm text-gray-700 max-w-xs">
                                  {branch.reasoning}
                                </p>
                              </td>
                              
                              <td className="p-4 text-center">
                                {branch.distance_to_nearest ? (
                                  <span className="text-sm text-gray-600">
                                    {branch.distance_to_nearest.toFixed(1)}km
                                  </span>
                                ) : (
                                  <span className="text-sm text-gray-400">-</span>
                                )}
                              </td>
                            </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    </CardContent>
                  </Card>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  )
}