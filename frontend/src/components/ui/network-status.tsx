"use client"

import React, { useEffect, useState } from 'react'
import { WifiOff, Wifi, AlertTriangle, CheckCircle } from 'lucide-react'
import { useOnlineStatus } from '@/hooks/use-online-status'
import { toast } from '@/hooks/use-toast'
import { Card, CardContent } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils'

// Network status indicator
export function NetworkStatusIndicator() {
  const isOnline = useOnlineStatus()
  const [showOfflineMessage, setShowOfflineMessage] = useState(false)

  useEffect(() => {
    if (!isOnline) {
      setShowOfflineMessage(true)
      toast({
        title: "Koneksi Terputus",
        description: "Anda sedang offline. Beberapa fitur mungkin tidak tersedia.",
        variant: "destructive",
        duration: 5000,
      })
    } else if (showOfflineMessage) {
      // User came back online
      setShowOfflineMessage(false)
      toast({
        title: "Koneksi Pulih",
        description: "Anda kembali online. Semua fitur tersedia kembali.",
        variant: "default",
        duration: 3000,
      })
    }
  }, [isOnline, showOfflineMessage])

  if (isOnline) {
    return null // Don't show anything when online
  }

  return (
    <div className="fixed top-4 right-4 z-50">
      <Card className="border-red-200 bg-red-50">
        <CardContent className="p-3">
          <div className="flex items-center space-x-2">
            <WifiOff className="w-4 h-4 text-red-600" />
            <span className="text-sm font-medium text-red-800">Offline</span>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

// Offline page component
export function OfflinePage() {
  const isOnline = useOnlineStatus()
  const [isRetrying, setIsRetrying] = useState(false)

  const handleRetry = async () => {
    setIsRetrying(true)
    
    // Try to make a simple network request to check connectivity
    try {
      await fetch('/api/health', { method: 'HEAD' })
      // If successful, reload the page
      window.location.reload()
    } catch (error) {
      toast({
        title: "Masih Offline",
        description: "Silakan periksa koneksi internet Anda dan coba lagi.",
        variant: "destructive",
      })
    } finally {
      setIsRetrying(false)
    }
  }

  if (isOnline) {
    return null
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-gray-50">
      <Card className="w-full max-w-md">
        <CardContent className="p-6 text-center">
          <div className="mx-auto mb-6 w-16 h-16 bg-red-100 rounded-full flex items-center justify-center">
            <WifiOff className="w-8 h-8 text-red-600" />
          </div>
          
          <h1 className="text-xl font-semibold text-gray-900 mb-2">
            Tidak Ada Koneksi Internet
          </h1>
          
          <p className="text-gray-600 mb-6">
            Aplikasi memerlukan koneksi internet untuk berfungsi. Silakan periksa koneksi Anda dan coba lagi.
          </p>
          
          <div className="space-y-3">
            <Button 
              onClick={handleRetry} 
              disabled={isRetrying}
              className="w-full"
            >
              {isRetrying ? (
                <>
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin mr-2" />
                  Memeriksa Koneksi...
                </>
              ) : (
                <>
                  <Wifi className="w-4 h-4 mr-2" />
                  Coba Lagi
                </>
              )}
            </Button>
            
            <div className="text-xs text-gray-500">
              <p className="mb-2">Tips untuk mengatasi masalah koneksi:</p>
              <ul className="text-left space-y-1">
                <li>• Periksa koneksi WiFi atau data seluler</li>
                <li>• Restart router atau modem</li>
                <li>• Coba pindah ke lokasi dengan sinyal lebih baik</li>
              </ul>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

// Network quality indicator
export function NetworkQualityIndicator() {
  const isOnline = useOnlineStatus()
  const [connectionQuality, setConnectionQuality] = useState<'good' | 'poor' | 'offline'>('good')
  const [responseTime, setResponseTime] = useState<number | null>(null)

  useEffect(() => {
    if (!isOnline) {
      setConnectionQuality('offline')
      return
    }

    const checkConnectionQuality = async () => {
      try {
        const startTime = Date.now()
        await fetch('/api/health', { method: 'HEAD' })
        const endTime = Date.now()
        const duration = endTime - startTime
        
        setResponseTime(duration)
        setConnectionQuality(duration > 2000 ? 'poor' : 'good')
      } catch (error) {
        setConnectionQuality('poor')
      }
    }

    // Check immediately and then every 30 seconds
    checkConnectionQuality()
    const interval = setInterval(checkConnectionQuality, 30000)

    return () => clearInterval(interval)
  }, [isOnline])

  const getIndicatorColor = () => {
    switch (connectionQuality) {
      case 'good':
        return 'text-green-600'
      case 'poor':
        return 'text-yellow-600'
      case 'offline':
        return 'text-red-600'
    }
  }

  const getIndicatorIcon = () => {
    switch (connectionQuality) {
      case 'good':
        return <Wifi className="w-4 h-4" />
      case 'poor':
        return <AlertTriangle className="w-4 h-4" />
      case 'offline':
        return <WifiOff className="w-4 h-4" />
    }
  }

  return (
    <div className={cn('flex items-center space-x-1', getIndicatorColor())}>
      {getIndicatorIcon()}
      {responseTime && connectionQuality === 'good' && (
        <span className="text-xs">{responseTime}ms</span>
      )}
    </div>
  )
}

// Hook for handling network-dependent operations
export function useNetworkAwareOperation() {
  const isOnline = useOnlineStatus()

  const executeWhenOnline = async <T,>(
    operation: () => Promise<T>,
    offlineMessage = "Operasi ini memerlukan koneksi internet"
  ): Promise<T | null> => {
    if (!isOnline) {
      toast({
        title: "Tidak Ada Koneksi",
        description: offlineMessage,
        variant: "destructive",
      })
      return null
    }

    try {
      return await operation()
    } catch (error) {
      // Check if error is network-related
      if (error instanceof Error && error.message.includes('fetch')) {
        toast({
          title: "Masalah Koneksi",
          description: "Terjadi masalah jaringan. Silakan periksa koneksi Anda.",
          variant: "destructive",
        })
      }
      throw error
    }
  }

  return {
    isOnline,
    executeWhenOnline,
  }
}

// Component wrapper that shows offline state
interface NetworkAwareWrapperProps {
  children: React.ReactNode
  fallback?: React.ReactNode
  showIndicator?: boolean
}

export function NetworkAwareWrapper({ 
  children, 
  fallback,
  showIndicator = true 
}: NetworkAwareWrapperProps) {
  const isOnline = useOnlineStatus()

  if (!isOnline) {
    return (
      <>
        {showIndicator && <NetworkStatusIndicator />}
        {fallback || <OfflinePage />}
      </>
    )
  }

  return (
    <>
      {showIndicator && <NetworkStatusIndicator />}
      {children}
    </>
  )
}