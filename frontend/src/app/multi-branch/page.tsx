'use client'

import React, { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Badge } from '@/components/ui/badge'
import { MapContainer } from '@/components/maps/map-container'
import { ExportResults } from '@/components/features/export/export-results'
import { useMultiBranch } from '@/hooks/use-multi-branch'
import { useToast } from '@/hooks/use-toast'
import { MultiBranchRequest } from '@/types'
import { 
  Building2, 
  MapPin, 
  AlertCircle,
  CheckCircle2,
  Play,
  Target,
  TrendingUp
} from 'lucide-react'

export default function MultiBranchPage() {
  const { toast } = useToast()
  const [branchCount, setBranchCount] = useState(3)
  const [category, setCategory] = useState('coffee_shop')
  const [city, setCity] = useState('surabaya')
  const [showResults, setShowResults] = useState(false)
  
  const {
    optimizeBranches,
    isOptimizing,
    optimizationResult,
    optimizationError,
    resetOptimization
  } = useMultiBranch()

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
    try {
      const request: MultiBranchRequest = {
        branch_count: branchCount,
        category,
        city,
        min_distance_km: 1.5,
        min_score_threshold: 60
      }
      
      optimizeBranches(request)
      setShowResults(true)
      
      toast({
        title: "Optimasi dimulai",
        description: `Mencari ${branchCount} lokasi optimal untuk ${category}`,
      })
    } catch (error: any) {
      toast({
        title: "Gagal memulai optimasi",
        description: error.message,
        variant: "destructive"
      })
    }
  }

  // Convert optimization results to map format
  const mapLocations = optimizationResult?.recommended_branches?.map((branch) => ({
    id: branch.branch_number.toString(),
    lat: branch.lat,
    lon: branch.lon,
    address: `${branch.area_name} (Skor: ${branch.score.toFixed(1)})`
  })) || []

  // Mock results for demo purposes
  const mockResults = optimizationResult || {
    recommended_branches: [
      {
        branch_number: 1,
        area_name: "Gubeng Pojok",
        lat: -7.2575,
        lon: 112.7521,
        score: 87.5,
        confidence: 0.92,
        reasoning: "Dekat dengan kampus dan area perkantoran, traffic tinggi pada jam sibuk",
        distance_to_nearest: null
      },
      {
        branch_number: 2,
        area_name: "Tunjungan Plaza",
        lat: -7.2636,
        lon: 112.7411,
        score: 85.2,
        confidence: 0.89,
        reasoning: "Area komersial dengan daya beli tinggi, akses transportasi mudah",
        distance_to_nearest: 2.1
      },
      {
        branch_number: 3,
        area_name: "Pakuwon Mall",
        lat: -7.2297,
        lon: 112.6789,
        score: 83.8,
        confidence: 0.87,
        reasoning: "Zona residensial menengah atas, potensi pelanggan tetap tinggi",
        distance_to_nearest: 3.2
      }
    ],
    total_coverage_score: 85.5,
    optimization_summary: "Berhasil menemukan 3 lokasi optimal dengan jarak minimum 2km antar cabang. Semua lokasi memiliki skor di atas 80 dengan potensi ROI yang baik.",
    constraints_applied: {
      min_distance_km: 1.5,
      min_score_threshold: 60,
      city: "surabaya"
    }
  }

  return (
    <div className="container mx-auto px-4 py-6 space-y-6">
      {/* Header */}
      <div className="text-center space-y-2">
        <h1 className="text-3xl font-bold flex items-center justify-center gap-2">
          <Building2 className="h-8 w-8" />
          Perencanaan Multi-Cabang
        </h1>
        <p className="text-gray-600 max-w-2xl mx-auto">
          Temukan lokasi optimal untuk membuka beberapa cabang sekaligus dengan 
          mempertimbangkan jarak minimum dan potensi pasar untuk menghindari kanibalisasi.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Content */}
        <div className="lg:col-span-2 space-y-6">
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
            </CardContent>
          </Card>

          {/* Results Panel */}
          {(showResults || optimizationResult) && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <span className="flex items-center gap-2">
                    <Target className="h-5 w-5" />
                    Hasil Optimasi
                  </span>
                  <Badge variant="outline">
                    {mockResults.recommended_branches.length} cabang direkomendasikan
                  </Badge>
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-6">
                {/* Summary Stats */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="text-center p-4 bg-blue-50 rounded-lg">
                    <div className="text-2xl font-bold text-blue-600">
                      {mockResults.recommended_branches.length}
                    </div>
                    <div className="text-sm text-blue-800">Cabang Optimal</div>
                  </div>
                  
                  <div className="text-center p-4 bg-green-50 rounded-lg">
                    <div className="text-2xl font-bold text-green-600">
                      {mockResults.total_coverage_score.toFixed(1)}
                    </div>
                    <div className="text-sm text-green-800">Skor Rata-rata</div>
                  </div>
                  
                  <div className="text-center p-4 bg-purple-50 rounded-lg">
                    <div className="text-2xl font-bold text-purple-600">
                      {mockResults.constraints_applied.min_distance_km}km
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
                  <p className="text-sm text-gray-700">{mockResults.optimization_summary}</p>
                </div>

                {/* Branch List */}
                <div className="space-y-4">
                  <h4 className="font-medium">Lokasi Cabang yang Direkomendasikan:</h4>
                  
                  {/* Mobile View */}
                  <div className="block md:hidden space-y-3">
                    {mockResults.recommended_branches.map((branch) => (
                      <Card key={branch.branch_number} className="border-l-4 border-l-blue-500">
                        <CardContent className="p-4">
                          <div className="flex items-center justify-between mb-2">
                            <div className="flex items-center gap-2">
                              <div className="w-6 h-6 bg-blue-500 text-white rounded-full flex items-center justify-center text-xs font-medium">
                                {branch.branch_number}
                              </div>
                              <span className="font-medium">{branch.area_name}</span>
                            </div>
                            <Badge variant="default">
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
                              {mockResults.recommended_branches.map((branch) => (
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
                                    <Badge variant="default">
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
              </CardContent>
            </Card>
          )}
        </div>

        {/* Sidebar */}
        <div className="space-y-4">
          {/* Map */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <MapPin className="h-5 w-5" />
                Peta Distribusi Cabang
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              <div className="h-80 rounded-lg overflow-hidden">
                <MapContainer
                  selectedLocations={mapLocations}
                  mode="multi-branch"
                />
              </div>
            </CardContent>
          </Card>

          {/* Export Results */}
          {(showResults || optimizationResult) && (
            <ExportResults
              data={{
                type: 'multi-branch',
                branches: mockResults.recommended_branches,
                summary: mockResults.optimization_summary,
                metadata: {
                  category: category,
                  requested_branches: branchCount,
                  total_coverage_score: mockResults.total_coverage_score,
                  constraints: mockResults.constraints_applied
                }
              }}
              title="Optimasi Multi-Cabang"
            />
          )}

          {/* Error Display */}
          {optimizationError && (
            <Card className="border-red-200 bg-red-50">
              <CardContent className="p-4">
                <div className="flex items-center gap-2 text-red-800">
                  <AlertCircle className="h-4 w-4" />
                  <span className="text-sm font-medium">Error</span>
                </div>
                <p className="text-sm text-red-700 mt-1">
                  {optimizationError.message}
                </p>
                <button
                  onClick={() => resetOptimization()}
                  className="mt-2 text-sm text-red-800 underline hover:no-underline"
                >
                  Coba Lagi
                </button>
              </CardContent>
            </Card>
          )}

          {/* Success Message */}
          {(showResults || optimizationResult) && (
            <Card className="border-green-200 bg-green-50">
              <CardContent className="p-4">
                <div className="flex items-center gap-2 text-green-800">
                  <CheckCircle2 className="h-4 w-4" />
                  <span className="text-sm font-medium">Optimasi Selesai</span>
                </div>
                <p className="text-sm text-green-700 mt-1">
                  Berhasil menemukan {mockResults.recommended_branches.length} lokasi 
                  optimal dengan skor rata-rata {mockResults.total_coverage_score.toFixed(1)}
                </p>
              </CardContent>
            </Card>
          )}

          {/* Info Panel */}
          <Card className="bg-blue-50 border-blue-200">
            <CardContent className="p-4">
              <div className="flex items-start gap-3">
                <div className="text-blue-600 text-xl">💡</div>
                <div className="text-sm text-blue-800">
                  <p className="font-medium mb-2">Tips Optimasi Multi-Cabang:</p>
                  <ul className="space-y-1 text-xs">
                    <li>• Jarak minimum 1.5km mencegah kanibalisasi antar cabang</li>
                    <li>• Skor minimum 60 memastikan lokasi memiliki potensi baik</li>
                    <li>• Algoritma mempertimbangkan coverage area dan aksesibilitas</li>
                    <li>• Hasil dapat diekspor untuk analisis lebih lanjut</li>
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