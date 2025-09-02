"use client"

import React, { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { ErrorBoundary } from '@/components/error/error-boundary'
import { ErrorFallback, withErrorBoundary } from '@/components/ui/error-fallback'
import { RetryWrapper, useRetry } from '@/components/ui/retry-wrapper'
import { NetworkAwareWrapper, useNetworkAwareOperation } from '@/components/ui/network-status'
import { LoadingButton, LoadingOverlay, AnalysisLoading } from '@/components/ui/loading-states'
import { 
  showNotification, 
  successNotifications, 
  errorNotifications, 
  warningNotifications,
  useConfirmation 
} from '@/components/ui/notifications'
import { useApiWithFeedback, useLocationAnalysis } from '@/hooks/use-api-with-feedback'
import { AlertTriangle, CheckCircle, Info, Zap } from 'lucide-react'

// Component that throws an error for testing
function ErrorThrowingComponent({ shouldThrow }: { shouldThrow: boolean }) {
  if (shouldThrow) {
    throw new Error('This is a test error from ErrorThrowingComponent')
  }
  
  return (
    <div className="p-4 bg-green-50 border border-green-200 rounded-md">
      <p className="text-green-800">Component loaded successfully!</p>
    </div>
  )
}

// Component with error boundary
const SafeErrorComponent = withErrorBoundary(ErrorThrowingComponent)

// API simulation component
function ApiTestComponent() {
  const { execute, loading, error } = useApiWithFeedback()
  const { analyzeLocation } = useLocationAnalysis()
  const [result, setResult] = useState<any>(null)

  const simulateSuccess = async () => {
    const result = await execute(
      () => Promise.resolve({ data: { score: 85, message: 'Analysis complete' } }),
      {
        loadingMessage: 'Analyzing location...',
        successMessage: 'Location analysis completed successfully!',
        showSuccessMessage: true,
      }
    )
    setResult(result)
  }

  const simulateError = async () => {
    await execute(
      () => Promise.reject(new Error('Simulated API error')),
      {
        loadingMessage: 'Processing request...',
      }
    )
  }

  const simulateNetworkError = async () => {
    await execute(
      () => Promise.reject(Object.assign(new Error('Network Error'), { code: 'ECONNABORTED' })),
      {
        loadingMessage: 'Connecting to server...',
      }
    )
  }

  const simulateRealAnalysis = async () => {
    const result = await analyzeLocation(-7.2575, 112.7521, 'restaurant')
    setResult(result)
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>API Error Handling Demo</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-2 gap-2">
          <LoadingButton 
            loading={loading} 
            onClick={simulateSuccess}
            loadingText="Processing..."
          >
            Simulate Success
          </LoadingButton>
          
          <LoadingButton 
            loading={loading} 
            onClick={simulateError}
            loadingText="Processing..."
          >
            Simulate Error
          </LoadingButton>
          
          <LoadingButton 
            loading={loading} 
            onClick={simulateNetworkError}
            loadingText="Connecting..."
          >
            Network Error
          </LoadingButton>
          
          <LoadingButton 
            loading={loading} 
            onClick={simulateRealAnalysis}
            loadingText="Analyzing..."
          >
            Real API Call
          </LoadingButton>
        </div>

        {error && (
          <div className="p-3 bg-red-50 border border-red-200 rounded-md">
            <p className="text-sm text-red-800">
              <strong>Error:</strong> {error.message}
            </p>
          </div>
        )}

        {result && (
          <div className="p-3 bg-green-50 border border-green-200 rounded-md">
            <p className="text-sm text-green-800">
              <strong>Success:</strong> {JSON.stringify(result, null, 2)}
            </p>
          </div>
        )}
      </CardContent>
    </Card>
  )
}

// Retry wrapper demo
function RetryDemo() {
  const [shouldFail, setShouldFail] = useState(true)
  const [attemptCount, setAttemptCount] = useState(0)

  const { execute, retry, error, loading, retryCount } = useRetry(async () => {
    setAttemptCount(prev => prev + 1)
    
    if (shouldFail && attemptCount < 2) {
      throw new Error(`Simulated failure (attempt ${attemptCount + 1})`)
    }
    
    // Success after 2 attempts
    setShouldFail(false)
    return Promise.resolve()
  })

  const reset = () => {
    setShouldFail(true)
    setAttemptCount(0)
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Retry Logic Demo</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex gap-2">
          <LoadingButton loading={loading} onClick={execute}>
            Execute Operation
          </LoadingButton>
          <LoadingButton loading={loading} onClick={retry} disabled={retryCount >= 3}>
            Manual Retry ({retryCount}/3)
          </LoadingButton>
          <Button variant="outline" onClick={reset}>
            Reset
          </Button>
        </div>

        <RetryWrapper
          error={error}
          loading={loading}
          onRetry={retry}
          maxRetries={3}
        >
          <div className="p-4 bg-green-50 border border-green-200 rounded-md">
            <p className="text-green-800">
              Operation completed successfully! (Attempts: {attemptCount})
            </p>
          </div>
        </RetryWrapper>
      </CardContent>
    </Card>
  )
}

// Notification demo
function NotificationDemo() {
  const { confirm, ConfirmationComponent } = useConfirmation()

  const showSuccessNotification = () => {
    showNotification(successNotifications.locationAnalyzed('Surabaya Center'))
  }

  const showErrorNotification = () => {
    showNotification(errorNotifications.networkError())
  }

  const showWarningNotification = () => {
    showNotification(warningNotifications.lowAccuracy(65))
  }

  const showInfoNotification = () => {
    showNotification({
      title: 'Tips Hari Ini',
      description: 'Gunakan filter kategori untuk hasil analisis yang lebih akurat.',
      type: 'info',
    })
  }

  const showConfirmationDialog = async () => {
    const confirmed = await confirm({
      title: 'Hapus Analisis',
      description: 'Apakah Anda yakin ingin menghapus analisis ini? Tindakan ini tidak dapat dibatalkan.',
      confirmText: 'Hapus',
      cancelText: 'Batal',
      variant: 'destructive',
      onConfirm: () => {
        showNotification({
          title: 'Analisis Dihapus',
          description: 'Analisis berhasil dihapus dari daftar Anda.',
          type: 'success',
        })
      },
    })
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Notification System Demo</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-2 gap-2">
          <Button onClick={showSuccessNotification} className="bg-green-600 hover:bg-green-700">
            <CheckCircle className="w-4 h-4 mr-2" />
            Success
          </Button>
          
          <Button onClick={showErrorNotification} variant="destructive">
            <AlertTriangle className="w-4 h-4 mr-2" />
            Error
          </Button>
          
          <Button onClick={showWarningNotification} className="bg-yellow-600 hover:bg-yellow-700">
            <AlertTriangle className="w-4 h-4 mr-2" />
            Warning
          </Button>
          
          <Button onClick={showInfoNotification} variant="outline">
            <Info className="w-4 h-4 mr-2" />
            Info
          </Button>
        </div>

        <Button onClick={showConfirmationDialog} variant="outline" className="w-full">
          Show Confirmation Dialog
        </Button>

        <ConfirmationComponent />
      </CardContent>
    </Card>
  )
}

// Loading states demo
function LoadingStatesDemo() {
  const [showOverlay, setShowOverlay] = useState(false)
  const [showAnalysis, setShowAnalysis] = useState(false)

  const simulateLoading = () => {
    setShowOverlay(true)
    setTimeout(() => setShowOverlay(false), 3000)
  }

  const simulateAnalysis = () => {
    setShowAnalysis(true)
    setTimeout(() => setShowAnalysis(false), 5000)
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Loading States Demo</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex gap-2">
          <Button onClick={simulateLoading}>
            Show Loading Overlay
          </Button>
          <Button onClick={simulateAnalysis}>
            Show Analysis Loading
          </Button>
        </div>

        <div className="relative">
          <div className="p-4 bg-gray-50 border rounded-md">
            <p>This content will be covered by loading overlay</p>
          </div>
          <LoadingOverlay show={showOverlay} message="Processing your request..." />
        </div>

        {showAnalysis && <AnalysisLoading />}
      </CardContent>
    </Card>
  )
}

export default function ErrorHandlingDemoPage() {
  const [throwError, setThrowError] = useState(false)
  const { isOnline } = useNetworkAwareOperation()

  return (
    <NetworkAwareWrapper>
      <div className="container mx-auto p-6 space-y-6">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Error Handling & User Feedback Demo
          </h1>
          <p className="text-gray-600">
            Comprehensive demonstration of error handling, loading states, and user feedback systems
          </p>
          
          <div className="mt-4 flex items-center justify-center space-x-4">
            <div className={`flex items-center space-x-2 ${isOnline ? 'text-green-600' : 'text-red-600'}`}>
              <div className={`w-2 h-2 rounded-full ${isOnline ? 'bg-green-500' : 'bg-red-500'}`}></div>
              <span className="text-sm">{isOnline ? 'Online' : 'Offline'}</span>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Error Boundary Demo */}
          <Card>
            <CardHeader>
              <CardTitle>Error Boundary Demo</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex gap-2">
                <Button 
                  onClick={() => setThrowError(!throwError)}
                  variant={throwError ? "destructive" : "default"}
                >
                  {throwError ? 'Fix Component' : 'Break Component'}
                </Button>
              </div>

              <ErrorBoundary>
                <SafeErrorComponent shouldThrow={throwError} />
              </ErrorBoundary>
            </CardContent>
          </Card>

          {/* API Error Handling */}
          <ApiTestComponent />

          {/* Retry Logic */}
          <RetryDemo />

          {/* Notifications */}
          <NotificationDemo />

          {/* Loading States */}
          <LoadingStatesDemo />

          {/* Error Fallback Variants */}
          <Card>
            <CardHeader>
              <CardTitle>Error Fallback Variants</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <h4 className="font-medium mb-2">Minimal Variant:</h4>
                <ErrorFallback 
                  variant="minimal" 
                  error={new Error('Sample error')} 
                  resetError={() => {}} 
                />
              </div>

              <div>
                <h4 className="font-medium mb-2">Detailed Variant:</h4>
                <ErrorFallback 
                  variant="detailed" 
                  error={new Error('Component failed to load data')} 
                  resetError={() => {}} 
                />
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Performance Monitoring Info */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center">
              <Zap className="w-5 h-5 mr-2" />
              System Status
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
              <div>
                <div className="text-2xl font-bold text-green-600">99.9%</div>
                <div className="text-sm text-gray-600">Uptime</div>
              </div>
              <div>
                <div className="text-2xl font-bold text-blue-600">1.2s</div>
                <div className="text-sm text-gray-600">Avg Response</div>
              </div>
              <div>
                <div className="text-2xl font-bold text-purple-600">0.1%</div>
                <div className="text-sm text-gray-600">Error Rate</div>
              </div>
              <div>
                <div className="text-2xl font-bold text-orange-600">Active</div>
                <div className="text-sm text-gray-600">Monitoring</div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </NetworkAwareWrapper>
  )
}