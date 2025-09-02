"use client"

import React from 'react'
import { AlertTriangle, RefreshCw, Home, Bug, Mail } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { cn } from '@/lib/utils'

interface ErrorFallbackProps {
  error?: Error
  resetError?: () => void
  className?: string
  variant?: 'minimal' | 'detailed' | 'full'
}

export function ErrorFallback({ 
  error, 
  resetError, 
  className,
  variant = 'detailed' 
}: ErrorFallbackProps) {
  const handleReportError = () => {
    const subject = encodeURIComponent('Error Report - Location Intelligence App')
    const body = encodeURIComponent(`
Error Details:
- Message: ${error?.message || 'Unknown error'}
- Stack: ${error?.stack || 'No stack trace'}
- URL: ${window.location.href}
- User Agent: ${navigator.userAgent}
- Timestamp: ${new Date().toISOString()}

Please describe what you were doing when this error occurred:
[Your description here]
    `)
    
    window.open(`mailto:support@locationintelligence.com?subject=${subject}&body=${body}`)
  }

  if (variant === 'minimal') {
    return (
      <div className={cn('flex items-center justify-center p-4', className)}>
        <div className="text-center">
          <AlertTriangle className="w-8 h-8 text-red-500 mx-auto mb-2" />
          <p className="text-sm text-gray-600 mb-3">Terjadi kesalahan</p>
          {resetError && (
            <Button variant="outline" size="sm" onClick={resetError}>
              <RefreshCw className="w-4 h-4 mr-2" />
              Coba Lagi
            </Button>
          )}
        </div>
      </div>
    )
  }

  if (variant === 'detailed') {
    return (
      <Card className={cn('border-red-200 bg-red-50', className)}>
        <CardContent className="p-6">
          <div className="flex items-start space-x-3">
            <AlertTriangle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
            <div className="flex-1">
              <h3 className="font-medium text-red-800 mb-1">
                Komponen Mengalami Masalah
              </h3>
              <p className="text-sm text-red-700 mb-4">
                {error?.message || 'Terjadi kesalahan yang tidak terduga pada komponen ini.'}
              </p>
              
              {resetError && (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={resetError}
                  className="border-red-300 text-red-700 hover:bg-red-100"
                >
                  <RefreshCw className="w-4 h-4 mr-2" />
                  Muat Ulang Komponen
                </Button>
              )}
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  // Full variant
  return (
    <div className={cn('min-h-screen flex items-center justify-center p-4 bg-gray-50', className)}>
      <Card className="w-full max-w-lg">
        <CardHeader className="text-center">
          <div className="mx-auto mb-4 w-16 h-16 bg-red-100 rounded-full flex items-center justify-center">
            <AlertTriangle className="w-8 h-8 text-red-600" />
          </div>
          <CardTitle className="text-xl text-red-800">
            Aplikasi Mengalami Masalah
          </CardTitle>
        </CardHeader>
        
        <CardContent className="space-y-6">
          <div className="text-center">
            <p className="text-gray-600 mb-4">
              Terjadi kesalahan yang tidak terduga. Tim pengembang telah diberitahu 
              dan sedang menangani masalah ini.
            </p>
            
            {process.env.NODE_ENV === 'development' && error && (
              <div className="p-4 bg-gray-100 border rounded-md text-left mb-4">
                <h4 className="font-medium text-gray-800 mb-2 flex items-center">
                  <Bug className="w-4 h-4 mr-2" />
                  Error Details (Development)
                </h4>
                <div className="text-xs font-mono text-gray-700 space-y-1">
                  <div><strong>Message:</strong> {error.message}</div>
                  {error.stack && (
                    <div>
                      <strong>Stack:</strong>
                      <pre className="mt-1 whitespace-pre-wrap text-xs">
                        {error.stack}
                      </pre>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
          
          <div className="flex flex-col gap-3">
            {resetError && (
              <Button onClick={resetError} className="w-full">
                <RefreshCw className="w-4 h-4 mr-2" />
                Coba Lagi
              </Button>
            )}
            
            <Button 
              variant="outline" 
              onClick={() => window.location.href = '/'}
              className="w-full"
            >
              <Home className="w-4 h-4 mr-2" />
              Kembali ke Beranda
            </Button>
            
            <Button 
              variant="outline" 
              onClick={handleReportError}
              className="w-full"
            >
              <Mail className="w-4 h-4 mr-2" />
              Laporkan Masalah
            </Button>
          </div>
          
          <div className="text-center">
            <p className="text-xs text-gray-500">
              Jika masalah terus berlanjut, silakan hubungi tim support kami.
            </p>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

// Component-specific error boundaries
export function withErrorBoundary<P extends object>(
  Component: React.ComponentType<P>,
  fallback?: React.ComponentType<{ error: Error; resetError: () => void }>
) {
  return function WrappedComponent(props: P) {
    return (
      <ErrorBoundary fallback={fallback}>
        <Component {...props} />
      </ErrorBoundary>
    )
  }
}

// Simple error boundary for functional components
class ErrorBoundary extends React.Component<
  { 
    children: React.ReactNode
    fallback?: React.ComponentType<{ error: Error; resetError: () => void }>
  },
  { hasError: boolean; error: Error | null }
> {
  constructor(props: any) {
    super(props)
    this.state = { hasError: false, error: null }
  }

  static getDerivedStateFromError(error: Error) {
    return { hasError: true, error }
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    console.error('Error caught by boundary:', error, errorInfo)
  }

  render() {
    if (this.state.hasError) {
      const resetError = () => this.setState({ hasError: false, error: null })
      
      if (this.props.fallback) {
        const FallbackComponent = this.props.fallback
        return <FallbackComponent error={this.state.error!} resetError={resetError} />
      }
      
      return <ErrorFallback error={this.state.error!} resetError={resetError} />
    }

    return this.props.children
  }
}