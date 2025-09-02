"use client"

import React, { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { ErrorBoundary } from './error-boundary'
import { RetryWrapper } from '@/components/ui/retry-wrapper'
import { LoadingOverlay, InlineLoading } from '@/components/ui/loading-states'
import { showNotification, errorNotifications, successNotifications } from '@/components/ui/notifications'
import { useApiWithFeedback } from '@/hooks/use-api-with-feedback'
import { useOnlineStatus } from '@/hooks/use-online-status'
import { CheckCircle, AlertTriangle, Wifi, WifiOff, Loader2 } from 'lucide-react'

// Simulated API service
class ApiService {
  static async analyzeLocation(lat: number, lng: number, category: string) {
    // Simulate network delay
    await new Promise(resolve => setTimeout(resolve, 1500))
    
    // Simulate random failures (30% chance)
    if (Math.random() < 0.3) {
      throw new Error('Location analysis failed: Server temporarily unavailable')
    }
    
    return {
      score: Math.floor(Math.random() * 100),
      factors: [
        { name: 'Population Density', value: Math.floor(Math.random() * 100), impact: 'positive' },
        { name: 'Competition Level', value: Math.floor(Math.random() * 100), impact: 'negative' },
        { name: 'Accessibility', value: Math.floor(Math.random() * 100), impact: 'positive' },
      ],
      confidence: Math.floor(Math.random() * 40) + 60,
    }
  }

  static async loadHeatmapData(category: string) {
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    if (Math.random() < 0.2) {
      throw new Error('Heatmap data unavailable: Cache miss')
    }
    
    return {
      hexagons: Array.from({ length: 50 }, (_, i) => ({
        id: i,
        lat: -7.25 + (Math.random() - 0.5) * 0.1,
        lng: 112.75 + (Math.random() - 0.5) * 0.1,
        score: Math.floor(Math.random() * 100),
      })),
    }
  }
}

// Location Analysis Component with Error Handling
function LocationAnalysisComponent() {
  const { execute, loading, error } = useApiWithFeedback()
  const [result, setResult] = useState<any>(null)
  const [selectedLocation, setSelectedLocation] = useState({ lat: -7.2575, lng: 112.7521 })

  const analyzeLocation = async () => {
    const data = await execute(
      () => ApiService.analyzeLocation(selectedLocation.lat, selectedLocation.lng, 'restaurant'),
      {
        loadingMessage: 'Menganalisis lokasi yang dipilih...',
        successMessage: 'Analisis lokasi berhasil diselesaikan',
        showSuccessMessage: true,
        onSuccess: (data) => {
          setResult(data)
          showNotification(successNotifications.locationAnalyzed('Lokasi Terpilih'))
        },
        onError: (error) => {
          showNotification(errorNotifications.analysisTimeout())
        }
      }
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          Analisis Lokasi
          <Badge variant={error ? 'destructive' : result ? 'default' : 'secondary'}>
            {error ? 'Error' : result ? 'Complete' : 'Ready'}
          </Badge>
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="text-sm text-gray-600">
          Lokasi: {selectedLocation.lat.toFixed(4)}, {selectedLocation.lng.toFixed(4)}
        </div>

        <Button onClick={analyzeLocation} disabled={loading} className="w-full">
          {loading ? (
            <>
              <Loader2 className="w-4 h-4 mr-2 animate-spin" />
              Menganalisis...
            </>
          ) : (
            'Analisis Lokasi'
          )}
        </Button>

        <RetryWrapper
          error={error}
          loading={loading}
          onRetry={analyzeLocation}
          maxRetries={3}
        >
          {result && (
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="font-medium">Skor Lokasi:</span>
                <Badge variant={result.score > 70 ? 'default' : result.score > 40 ? 'secondary' : 'destructive'}>
                  {result.score}/100
                </Badge>
              </div>
              
              <div className="space-y-2">
                <div className="text-sm font-medium">Faktor Penilaian:</div>
                {result.factors.map((factor: any, index: number) => (
                  <div key={index} className="flex items-center justify-between text-sm">
                    <span>{factor.name}</span>
                    <span className={factor.impact === 'positive' ? 'text-green-600' : 'text-red-600'}>
                      {factor.value}%
                    </span>
                  </div>
                ))}
              </div>
              
              <div className="text-sm text-gray-600">
                Tingkat Kepercayaan: {result.confidence}%
              </div>
            </div>
          )}
        </RetryWrapper>
      </CardContent>
    </Card>
  )
}

// Heatmap Component with Error Handling
function HeatmapComponent() {
  const { execute, loading, error } = useApiWithFeedback()
  const [heatmapData, setHeatmapData] = useState<any>(null)
  const [category, setCategory] = useState('restaurant')

  const loadHeatmap = async () => {
    const data = await execute(
      () => ApiService.loadHeatmapData(category),
      {
        loadingMessage: 'Memuat data heatmap...',
        successMessage: 'Data heatmap berhasil dimuat',
        showSuccessMessage: true,
        retries: 2,
        onSuccess: setHeatmapData,
      }
    )
  }

  useEffect(() => {
    loadHeatmap()
  }, [category])

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          Heatmap Data
          <Badge variant={error ? 'destructive' : heatmapData ? 'default' : 'secondary'}>
            {error ? 'Failed' : heatmapData ? 'Loaded' : 'Loading'}
          </Badge>
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex gap-2">
          {['restaurant', 'retail', 'service'].map((cat) => (
            <Button
              key={cat}
              variant={category === cat ? 'default' : 'outline'}
              size="sm"
              onClick={() => setCategory(cat)}
              disabled={loading}
            >
              {cat}
            </Button>
          ))}
        </div>

        <div className="relative">
          <div className="h-32 bg-gray-100 rounded-md flex items-center justify-center">
            {loading ? (
              <InlineLoading text="Memuat heatmap..." />
            ) : error ? (
              <div className="text-center text-red-600">
                <AlertTriangle className="w-8 h-8 mx-auto mb-2" />
                <div className="text-sm">Gagal memuat data</div>
              </div>
            ) : heatmapData ? (
              <div className="text-center text-green-600">
                <CheckCircle className="w-8 h-8 mx-auto mb-2" />
                <div className="text-sm">{heatmapData.hexagons.length} area dimuat</div>
              </div>
            ) : (
              <div className="text-gray-500 text-sm">Pilih kategori untuk memuat data</div>
            )}
          </div>

          <LoadingOverlay show={loading} message="Memproses data heatmap..." />
        </div>

        {error && (
          <Button variant="outline" onClick={loadHeatmap} className="w-full">
            <Loader2 className="w-4 h-4 mr-2" />
            Coba Muat Ulang
          </Button>
        )}
      </CardContent>
    </Card>
  )
}

// Network Status Component
function NetworkStatusComponent() {
  const isOnline = useOnlineStatus()
  const [connectionHistory, setConnectionHistory] = useState<Array<{ time: string; status: boolean }>>([])

  useEffect(() => {
    setConnectionHistory(prev => [
      ...prev.slice(-4), // Keep last 4 entries
      { time: new Date().toLocaleTimeString(), status: isOnline }
    ])
  }, [isOnline])

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          Status Jaringan
          <Badge variant={isOnline ? 'default' : 'destructive'}>
            {isOnline ? (
              <>
                <Wifi className="w-3 h-3 mr-1" />
                Online
              </>
            ) : (
              <>
                <WifiOff className="w-3 h-3 mr-1" />
                Offline
              </>
            )}
          </Badge>
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="text-sm text-gray-600">
          Status koneksi saat ini: {isOnline ? 'Terhubung' : 'Terputus'}
        </div>

        {connectionHistory.length > 0 && (
          <div className="space-y-2">
            <div className="text-sm font-medium">Riwayat Koneksi:</div>
            <div className="space-y-1">
              {connectionHistory.map((entry, index) => (
                <div key={index} className="flex items-center justify-between text-xs">
                  <span>{entry.time}</span>
                  <Badge variant={entry.status ? 'default' : 'destructive'} className="text-xs">
                    {entry.status ? 'Online' : 'Offline'}
                  </Badge>
                </div>
              ))}
            </div>
          </div>
        )}

        {!isOnline && (
          <div className="p-3 bg-yellow-50 border border-yellow-200 rounded-md">
            <div className="text-sm text-yellow-800">
              Beberapa fitur mungkin tidak tersedia saat offline.
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  )
}

// Main Integration Component
export function ErrorHandlingIntegration() {
  const [showOverlay, setShowOverlay] = useState(false)

  const simulateGlobalError = () => {
    throw new Error('Simulated global application error')
  }

  const simulateLoadingOperation = () => {
    setShowOverlay(true)
    setTimeout(() => {
      setShowOverlay(false)
      showNotification(successNotifications.reportGenerated())
    }, 3000)
  }

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">
          Integrated Error Handling Demo
        </h2>
        <p className="text-gray-600">
          Real-world demonstration of error handling across different components
        </p>
      </div>

      <div className="flex gap-4 justify-center">
        <Button onClick={simulateLoadingOperation}>
          Simulate Long Operation
        </Button>
        <Button variant="destructive" onClick={simulateGlobalError}>
          Trigger Global Error
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <ErrorBoundary>
          <LocationAnalysisComponent />
        </ErrorBoundary>

        <ErrorBoundary>
          <HeatmapComponent />
        </ErrorBoundary>

        <ErrorBoundary>
          <NetworkStatusComponent />
        </ErrorBoundary>
      </div>

      <LoadingOverlay 
        show={showOverlay} 
        message="Generating comprehensive report..." 
      />
    </div>
  )
}