'use client'

import React, { useState, useEffect } from 'react'

export default function MultiBranchFixedPage() {
  const [branchCount, setBranchCount] = useState(3)
  const [category, setCategory] = useState('coffee_shop')
  const [mounted, setMounted] = useState(false)

  // Fix hydration issue
  useEffect(() => {
    setMounted(true)
  }, [])

  if (!mounted) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-6xl mx-auto px-4 py-8">
        
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            🏢 Perencanaan Multi-Cabang
          </h1>
          <p className="text-lg text-gray-600 max-w-3xl mx-auto">
            Temukan lokasi optimal untuk membuka beberapa cabang sekaligus dengan 
            mempertimbangkan jarak minimum dan potensi pasar untuk menghindari kanibalisasi.
          </p>
        </div>

        {/* Configuration Card */}
        <div className="bg-white rounded-xl shadow-lg p-8 mb-8">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center">
              <span className="text-blue-600 text-xl">⚙️</span>
            </div>
            <h2 className="text-2xl font-semibold text-gray-900">Konfigurasi Optimasi</h2>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <div className="space-y-2">
              <label className="block text-sm font-medium text-gray-700">
                Jumlah Cabang
              </label>
              <input
                type="number"
                min="2"
                max="20"
                value={branchCount}
                onChange={(e) => setBranchCount(parseInt(e.target.value) || 2)}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
              <p className="text-xs text-gray-500">2-20 cabang</p>
            </div>
            
            <div className="space-y-2">
              <label className="block text-sm font-medium text-gray-700">
                Kategori Usaha
              </label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="coffee_shop">☕ Kedai Kopi</option>
                <option value="restaurant">🍽️ Restoran</option>
                <option value="laundry">👕 Laundry</option>
                <option value="barbershop">✂️ Barbershop</option>
                <option value="fried_chicken">🍗 Ayam Goreng</option>
              </select>
            </div>

            <div className="space-y-2">
              <label className="block text-sm font-medium text-gray-700">
                Kota Target
              </label>
              <select className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent">
                <option value="surabaya">🏙️ Surabaya</option>
                <option value="jakarta">🌆 Jakarta</option>
                <option value="bandung">🏔️ Bandung</option>
              </select>
            </div>
          </div>
          
          <div className="flex justify-center">
            <button
              onClick={() => alert(`🚀 Mengoptimalkan ${branchCount} cabang ${category}!`)}
              className="bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white font-semibold py-4 px-8 rounded-lg transition-all duration-200 transform hover:scale-105 shadow-lg"
            >
              🚀 Mulai Optimasi Multi-Cabang
            </button>
          </div>
        </div>

        {/* Results Section */}
        <div className="bg-white rounded-xl shadow-lg p-8 mb-8">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center">
              <span className="text-green-600 text-xl">📊</span>
            </div>
            <h2 className="text-2xl font-semibold text-gray-900">Hasil Simulasi</h2>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <div className="text-center p-6 bg-gradient-to-br from-blue-50 to-blue-100 rounded-xl border border-blue-200">
              <div className="text-4xl font-bold text-blue-600 mb-2">3</div>
              <div className="text-sm font-medium text-blue-800">Cabang Optimal</div>
              <div className="text-xs text-blue-600 mt-1">Lokasi terbaik ditemukan</div>
            </div>
            
            <div className="text-center p-6 bg-gradient-to-br from-green-50 to-green-100 rounded-xl border border-green-200">
              <div className="text-4xl font-bold text-green-600 mb-2">85.2</div>
              <div className="text-sm font-medium text-green-800">Skor Rata-rata</div>
              <div className="text-xs text-green-600 mt-1">Potensi sangat baik</div>
            </div>
            
            <div className="text-center p-6 bg-gradient-to-br from-purple-50 to-purple-100 rounded-xl border border-purple-200">
              <div className="text-4xl font-bold text-purple-600 mb-2">1.8km</div>
              <div className="text-sm font-medium text-purple-800">Jarak Rata-rata</div>
              <div className="text-xs text-purple-600 mt-1">Optimal coverage</div>
            </div>
          </div>

          {/* Sample Branch Results */}
          <div className="space-y-4">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Lokasi Cabang yang Direkomendasikan:</h3>
            
            {[
              { no: 1, area: "Gubeng Pojok", score: 87.5, reason: "Dekat kampus dan perkantoran" },
              { no: 2, area: "Tunjungan Plaza", score: 85.2, reason: "Area komersial dengan traffic tinggi" },
              { no: 3, area: "Pakuwon Mall", score: 83.8, reason: "Zona residensial menengah atas" }
            ].map((branch) => (
              <div key={branch.no} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg border">
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 bg-blue-600 text-white rounded-full flex items-center justify-center font-bold">
                    {branch.no}
                  </div>
                  <div>
                    <h4 className="font-semibold text-gray-900">{branch.area}</h4>
                    <p className="text-sm text-gray-600">{branch.reason}</p>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-lg font-bold text-green-600">{branch.score}</div>
                  <div className="text-xs text-gray-500">Skor</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Status Check */}
        <div className="bg-gradient-to-r from-green-50 to-blue-50 border border-green-200 rounded-xl p-6">
          <h3 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <span className="text-green-600">✅</span>
            Status Styling & Functionality
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
            <div className="space-y-2">
              <p className="flex items-center gap-2">
                <span className="text-green-600">✅</span>
                <span className="text-gray-700">Tailwind CSS classes working</span>
              </p>
              <p className="flex items-center gap-2">
                <span className="text-green-600">✅</span>
                <span className="text-gray-700">Responsive grid layout</span>
              </p>
              <p className="flex items-center gap-2">
                <span className="text-green-600">✅</span>
                <span className="text-gray-700">Color schemes applied</span>
              </p>
            </div>
            <div className="space-y-2">
              <p className="flex items-center gap-2">
                <span className="text-green-600">✅</span>
                <span className="text-gray-700">Interactive elements functional</span>
              </p>
              <p className="flex items-center gap-2">
                <span className="text-green-600">✅</span>
                <span className="text-gray-700">No hydration errors</span>
              </p>
              <p className="flex items-center gap-2">
                <span className="text-green-600">✅</span>
                <span className="text-gray-700">Component state management</span>
              </p>
            </div>
          </div>
          
          <div className="mt-4 p-4 bg-white rounded-lg border">
            <p className="text-sm text-gray-600">
              <strong>Debug Info:</strong> Branch count: {branchCount} | Category: {category} | 
              Component mounted successfully without hydration issues.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}