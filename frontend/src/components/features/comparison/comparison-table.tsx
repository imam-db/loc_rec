'use client'

import React from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { X, MapPin, TrendingUp, TrendingDown, Star } from 'lucide-react'
import { LocationComparison } from '@/types'

interface ComparisonTableProps {
  comparisons: LocationComparison[]
  onLocationRemove: (locationId: string) => void
  bestLocationId?: string
}

export function ComparisonTable({ 
  comparisons, 
  onLocationRemove, 
  bestLocationId 
}: ComparisonTableProps) {
  if (comparisons.length === 0) {
    return (
      <Card className="w-full">
        <CardContent className="p-8 text-center">
          <MapPin className="mx-auto h-12 w-12 text-gray-400 mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            Belum Ada Lokasi untuk Dibandingkan
          </h3>
          <p className="text-gray-500">
            Pilih 2-3 lokasi di peta untuk memulai perbandingan
          </p>
        </CardContent>
      </Card>
    )
  }



  const getScoreBadgeVariant = (score: number) => {
    if (score >= 80) return 'default'
    if (score >= 60) return 'secondary'
    return 'destructive'
  }

  return (
    <div className="w-full space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold">Perbandingan Lokasi</h2>
        <Badge variant="outline">
          {comparisons.length} lokasi dipilih
        </Badge>
      </div>

      {/* Mobile View - Stacked Cards */}
      <div className="block md:hidden space-y-4">
        {comparisons.map((comparison, index) => (
          <Card 
            key={comparison.location.id} 
            className={`relative ${
              bestLocationId === comparison.location.id 
                ? 'ring-2 ring-green-500 bg-green-50' 
                : ''
            }`}
          >
            <CardHeader className="pb-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <CardTitle className="text-lg">
                    {comparison.location.name || `Lokasi ${index + 1}`}
                  </CardTitle>
                  {bestLocationId === comparison.location.id && (
                    <Star className="h-4 w-4 text-yellow-500 fill-current" />
                  )}
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => onLocationRemove(comparison.location.id)}
                  className="h-8 w-8 p-0"
                >
                  <X className="h-4 w-4" />
                </Button>
              </div>
              <div className="flex items-center gap-2">
                <Badge variant={getScoreBadgeVariant(comparison.score)}>
                  Skor: {comparison.score}
                </Badge>
                <Badge variant="outline">
                  Confidence: {Math.round(comparison.confidence * 100)}%
                </Badge>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <h4 className="font-medium text-green-700 mb-2 flex items-center gap-1">
                  <TrendingUp className="h-4 w-4" />
                  Keunggulan
                </h4>
                <ul className="text-sm space-y-1">
                  {comparison.pros.map((pro, idx) => (
                    <li key={idx} className="flex items-start gap-2">
                      <span className="text-green-600 mt-1">•</span>
                      <span>{pro}</span>
                    </li>
                  ))}
                </ul>
              </div>
              
              <div>
                <h4 className="font-medium text-red-700 mb-2 flex items-center gap-1">
                  <TrendingDown className="h-4 w-4" />
                  Kelemahan
                </h4>
                <ul className="text-sm space-y-1">
                  {comparison.cons.map((con, idx) => (
                    <li key={idx} className="flex items-start gap-2">
                      <span className="text-red-600 mt-1">•</span>
                      <span>{con}</span>
                    </li>
                  ))}
                </ul>
              </div>

              <div className="pt-2 border-t">
                <h4 className="font-medium mb-2">Rekomendasi</h4>
                <p className="text-sm text-gray-600">{comparison.recommendation}</p>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Desktop View - Table */}
      <div className="hidden md:block">
        <Card>
          <CardContent className="p-0">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b bg-gray-50">
                    <th className="text-left p-4 font-medium">Lokasi</th>
                    <th className="text-center p-4 font-medium">Skor</th>
                    <th className="text-left p-4 font-medium">Keunggulan</th>
                    <th className="text-left p-4 font-medium">Kelemahan</th>
                    <th className="text-left p-4 font-medium">Rekomendasi</th>
                    <th className="text-center p-4 font-medium">Aksi</th>
                  </tr>
                </thead>
                <tbody>
                  {comparisons.map((comparison, index) => (
                    <tr 
                      key={comparison.location.id}
                      className={`border-b hover:bg-gray-50 ${
                        bestLocationId === comparison.location.id 
                          ? 'bg-green-50 border-green-200' 
                          : ''
                      }`}
                    >
                      <td className="p-4">
                        <div className="flex items-center gap-2">
                          <div>
                            <div className="font-medium flex items-center gap-2">
                              {comparison.location.name || `Lokasi ${index + 1}`}
                              {bestLocationId === comparison.location.id && (
                                <Star className="h-4 w-4 text-yellow-500 fill-current" />
                              )}
                            </div>
                            <div className="text-sm text-gray-500">
                              {comparison.location.lat.toFixed(4)}, {comparison.location.lon.toFixed(4)}
                            </div>
                          </div>
                        </div>
                      </td>
                      
                      <td className="p-4 text-center">
                        <div className="flex flex-col items-center gap-1">
                          <Badge variant={getScoreBadgeVariant(comparison.score)}>
                            {comparison.score}
                          </Badge>
                          <div className="text-xs text-gray-500">
                            {Math.round(comparison.confidence * 100)}% confidence
                          </div>
                        </div>
                      </td>
                      
                      <td className="p-4">
                        <ul className="text-sm space-y-1 max-w-xs">
                          {comparison.pros.slice(0, 3).map((pro, idx) => (
                            <li key={idx} className="flex items-start gap-2">
                              <span className="text-green-600 mt-1 text-xs">•</span>
                              <span className="text-green-700">{pro}</span>
                            </li>
                          ))}
                          {comparison.pros.length > 3 && (
                            <li className="text-xs text-gray-500">
                              +{comparison.pros.length - 3} lainnya
                            </li>
                          )}
                        </ul>
                      </td>
                      
                      <td className="p-4">
                        <ul className="text-sm space-y-1 max-w-xs">
                          {comparison.cons.slice(0, 3).map((con, idx) => (
                            <li key={idx} className="flex items-start gap-2">
                              <span className="text-red-600 mt-1 text-xs">•</span>
                              <span className="text-red-700">{con}</span>
                            </li>
                          ))}
                          {comparison.cons.length > 3 && (
                            <li className="text-xs text-gray-500">
                              +{comparison.cons.length - 3} lainnya
                            </li>
                          )}
                        </ul>
                      </td>
                      
                      <td className="p-4">
                        <p className="text-sm text-gray-600 max-w-xs">
                          {comparison.recommendation}
                        </p>
                      </td>
                      
                      <td className="p-4 text-center">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => onLocationRemove(comparison.location.id)}
                          className="h-8 w-8 p-0"
                        >
                          <X className="h-4 w-4" />
                        </Button>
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
  )
}