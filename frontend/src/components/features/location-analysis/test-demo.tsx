"use client"

import React from 'react'
import { LocationAnalysis } from './location-analysis'
import { LocationScore } from '@/types'

// Mock data for testing
const mockLocationScore: LocationScore = {
  score: 78,
  h3_id: "8a1fb46622dffff",
  factors: [
    {
      name: "Kepadatan Penduduk",
      value: "12,500",
      score: 8.5,
      description: "Area dengan kepadatan penduduk tinggi, cocok untuk bisnis dengan target pasar luas",
      impact: "positive"
    },
    {
      name: "Tingkat Persaingan",
      value: "3",
      score: 6.0,
      description: "Terdapat beberapa pesaing di area ini, namun masih ada ruang untuk kompetisi",
      impact: "negative"
    },
    {
      name: "Aksesibilitas Transportasi",
      value: "8.2",
      score: 8.2,
      description: "Lokasi mudah diakses dengan transportasi umum dan jalan raya utama",
      impact: "positive"
    },
    {
      name: "Daya Beli Masyarakat",
      value: "Rp 4,200,000",
      score: 7.5,
      description: "Pendapatan rata-rata masyarakat cukup baik untuk target pasar menengah",
      impact: "positive"
    }
  ],
  recommendation: "Lokasi ini sangat cocok untuk membuka coffee shop dengan target pasar menengah ke atas. Kepadatan penduduk yang tinggi dan aksesibilitas yang baik menjadi faktor pendukung utama.",
  confidence: 0.85
}

import { useOnlineStatus } from '@/hooks/use-online-status'

export function LocationAnalysisTestDemo() {
  const [loading, setLoading] = React.useState(false)
  const [showResults, setShowResults] = React.useState(false)
  const [error, setError] = React.useState<string | null>(null)
  const [testMode, setTestMode] = React.useState<'success' | 'error' | 'offline'>('success')
  const isOnline = useOnlineStatus()

  const handleTest = () => {
    setLoading(true)
    setError(null)
    setShowResults(false)

    setTimeout(() => {
      setLoading(false)
      
      if (testMode === 'error') {
        setError('Gagal terhubung ke server. Silakan periksa koneksi internet Anda.')
      } else if (testMode === 'offline') {
        setError('Tidak ada koneksi internet')
      } else {
        setShowResults(true)
      }
    }, 2000)
  }

  const handleRetry = () => {
    setError(null)
    setShowResults(false)
    handleTest()
  }

  return (
    <div className="max-w-4xl mx-auto p-4 sm:p-6 space-y-4 sm:space-y-6">
      <div className="text-center space-y-4">
        <h1 className="text-xl sm:text-2xl font-bold">Location Analysis Components Test</h1>
        
        {/* Test mode selector */}
        <div className="flex flex-wrap justify-center gap-2">
          <button
            onClick={() => setTestMode('success')}
            className={`px-3 py-1 text-sm rounded ${
              testMode === 'success' 
                ? 'bg-green-600 text-white' 
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            Success
          </button>
          <button
            onClick={() => setTestMode('error')}
            className={`px-3 py-1 text-sm rounded ${
              testMode === 'error' 
                ? 'bg-red-600 text-white' 
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            Error
          </button>
          <button
            onClick={() => setTestMode('offline')}
            className={`px-3 py-1 text-sm rounded ${
              testMode === 'offline' 
                ? 'bg-orange-600 text-white' 
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            Offline
          </button>
        </div>

        <button
          onClick={handleTest}
          disabled={loading}
          className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50 text-sm sm:text-base"
        >
          {loading ? "Testing..." : `Test ${testMode} Mode`}
        </button>

        {/* Online status indicator */}
        <div className="flex items-center justify-center gap-2 text-sm">
          <div className={`h-2 w-2 rounded-full ${isOnline ? 'bg-green-500' : 'bg-red-500'}`}></div>
          <span className={isOnline ? 'text-green-700' : 'text-red-700'}>
            {isOnline ? 'Online' : 'Offline'}
          </span>
        </div>
      </div>

      <LocationAnalysis
        score={showResults ? mockLocationScore : undefined}
        loading={loading}
        error={error}
        onRetry={handleRetry}
        isOffline={testMode === 'offline' || !isOnline}
      />
    </div>
  )
}