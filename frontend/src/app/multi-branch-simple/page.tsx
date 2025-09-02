'use client'

import React, { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Building2, Play } from 'lucide-react'

export default function MultiBranchSimplePage() {
  const [branchCount, setBranchCount] = useState(3)
  const [category, setCategory] = useState('coffee_shop')
  const [city, setCity] = useState('surabaya')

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
    alert(`Optimizing ${branchCount} branches for ${category} in ${city}`)
  }

  return (
    <div className="container mx-auto px-4 py-6 space-y-6">
      {/* Header */}
      <div className="text-center space-y-2">
        <h1 className="text-3xl font-bold flex items-center justify-center gap-2">
          <Building2 className="h-8 w-8" />
          Perencanaan Multi-Cabang (Simple)
        </h1>
        <p className="text-gray-600 max-w-2xl mx-auto">
          Versi sederhana untuk testing styling dan functionality.
        </p>
      </div>

      {/* Configuration Panel */}
      <Card className="max-w-2xl mx-auto">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Building2 className="h-5 w-5" />
            Konfigurasi Multi-Cabang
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
              />
              <p className="text-xs text-gray-500">2-20 cabang</p>
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium">Kategori Usaha</label>
              <Select value={category} onValueChange={setCategory}>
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
              <Select value={city} onValueChange={setCity}>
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
              size="lg"
              className="min-w-48"
            >
              <Play className="h-4 w-4 mr-2" />
              Mulai Optimasi
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Test Results */}
      <Card className="max-w-4xl mx-auto">
        <CardHeader>
          <CardTitle>Hasil Test</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="text-center p-4 bg-blue-50 rounded-lg">
              <div className="text-2xl font-bold text-blue-600">3</div>
              <div className="text-sm text-blue-800">Cabang Optimal</div>
            </div>
            
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <div className="text-2xl font-bold text-green-600">75.5</div>
              <div className="text-sm text-green-800">Skor Rata-rata</div>
            </div>
            
            <div className="text-center p-4 bg-purple-50 rounded-lg">
              <div className="text-2xl font-bold text-purple-600">1.5km</div>
              <div className="text-sm text-purple-800">Jarak Minimum</div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}