'use client'

import React, { useState } from 'react'

export default function MultiBranchMinimalPage() {
  const [branchCount, setBranchCount] = useState(3)
  const [category, setCategory] = useState('coffee_shop')

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Inline styles as fallback */}
      <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '24px' }}>
        
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            🏢 Perencanaan Multi-Cabang (Minimal)
          </h1>
          <p className="text-gray-600 max-w-2xl mx-auto">
            Versi minimal untuk testing - jika styling tidak muncul, ada masalah dengan CSS loading.
          </p>
        </div>

        {/* Configuration Card */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-xl font-semibold mb-4">Konfigurasi</h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Jumlah Cabang
              </label>
              <input
                type="number"
                min="2"
                max="20"
                value={branchCount}
                onChange={(e) => setBranchCount(parseInt(e.target.value) || 2)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Kategori Usaha
              </label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="coffee_shop">Kedai Kopi</option>
                <option value="restaurant">Restoran</option>
                <option value="laundry">Laundry</option>
                <option value="barbershop">Barbershop</option>
                <option value="fried_chicken">Ayam Goreng</option>
              </select>
            </div>
          </div>
          
          <button
            onClick={() => alert(`Optimizing ${branchCount} ${category} branches`)}
            className="w-full md:w-auto bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-6 rounded-md transition-colors"
          >
            🚀 Mulai Optimasi
          </button>
        </div>

        {/* Results Card */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-semibold mb-4">Hasil Simulasi</h2>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="text-center p-4 bg-blue-50 rounded-lg">
              <div className="text-3xl font-bold text-blue-600 mb-1">3</div>
              <div className="text-sm text-blue-800">Cabang Optimal</div>
            </div>
            
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <div className="text-3xl font-bold text-green-600 mb-1">75.5</div>
              <div className="text-sm text-green-800">Skor Rata-rata</div>
            </div>
            
            <div className="text-center p-4 bg-purple-50 rounded-lg">
              <div className="text-3xl font-bold text-purple-600 mb-1">1.5km</div>
              <div className="text-sm text-purple-800">Jarak Minimum</div>
            </div>
          </div>
          
          <div className="mt-6 p-4 bg-gray-50 rounded-lg">
            <h3 className="font-medium text-gray-900 mb-2">Status Styling:</h3>
            <ul className="text-sm text-gray-600 space-y-1">
              <li>✅ Jika card ini memiliki background putih dan shadow, CSS dasar bekerja</li>
              <li>✅ Jika grid layout terlihat rapi, responsive classes bekerja</li>
              <li>✅ Jika warna-warna terlihat (biru, hijau, ungu), color classes bekerja</li>
              <li>❌ Jika semuanya terlihat polos tanpa styling, ada masalah CSS loading</li>
            </ul>
          </div>
        </div>

        {/* Debug Info */}
        <div className="mt-6 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
          <h3 className="font-medium text-yellow-800 mb-2">Debug Information:</h3>
          <div className="text-sm text-yellow-700">
            <p>Current branch count: {branchCount}</p>
            <p>Current category: {category}</p>
            <p>Component rendered successfully</p>
          </div>
        </div>
      </div>
    </div>
  )
}