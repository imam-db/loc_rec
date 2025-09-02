"use client"

import React from 'react'
import { Loader2, MapPin, BarChart3, Users, Zap } from 'lucide-react'
import { Card, CardContent } from '@/components/ui/card'
import { cn } from '@/lib/utils'

// Basic loading spinner
interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg'
  className?: string
}

export function LoadingSpinner({ size = 'md', className }: LoadingSpinnerProps) {
  const sizeClasses = {
    sm: 'w-4 h-4',
    md: 'w-6 h-6',
    lg: 'w-8 h-8',
  }

  return (
    <Loader2 
      className={cn('animate-spin', sizeClasses[size], className)} 
    />
  )
}

// Loading button state
interface LoadingButtonProps {
  loading: boolean
  children: React.ReactNode
  loadingText?: string
  className?: string
  disabled?: boolean
  onClick?: () => void
}

export function LoadingButton({ 
  loading, 
  children, 
  loadingText = "Memproses...", 
  className,
  disabled,
  onClick 
}: LoadingButtonProps) {
  return (
    <button
      className={cn(
        'inline-flex items-center justify-center px-4 py-2 rounded-md font-medium transition-colors',
        'bg-blue-600 text-white hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed',
        className
      )}
      disabled={loading || disabled}
      onClick={onClick}
    >
      {loading && <LoadingSpinner size="sm" className="mr-2" />}
      {loading ? loadingText : children}
    </button>
  )
}

// Full page loading
interface PageLoadingProps {
  message?: string
  description?: string
}

export function PageLoading({ 
  message = "Memuat...", 
  description = "Silakan tunggu sebentar" 
}: PageLoadingProps) {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="text-center">
        <LoadingSpinner size="lg" className="mx-auto mb-4 text-blue-600" />
        <h2 className="text-xl font-semibold text-gray-900 mb-2">{message}</h2>
        <p className="text-gray-600">{description}</p>
      </div>
    </div>
  )
}

// Card loading skeleton
export function CardSkeleton() {
  return (
    <Card>
      <CardContent className="p-6">
        <div className="animate-pulse">
          <div className="h-4 bg-gray-200 rounded w-3/4 mb-4"></div>
          <div className="h-4 bg-gray-200 rounded w-1/2 mb-2"></div>
          <div className="h-4 bg-gray-200 rounded w-2/3"></div>
        </div>
      </CardContent>
    </Card>
  )
}

// Map loading state
export function MapLoading() {
  return (
    <div className="w-full h-96 bg-gray-100 rounded-lg flex items-center justify-center">
      <div className="text-center">
        <MapPin className="w-12 h-12 mx-auto mb-4 text-gray-400 animate-pulse" />
        <p className="text-gray-600">Memuat peta...</p>
      </div>
    </div>
  )
}

// Analysis loading state
export function AnalysisLoading() {
  return (
    <Card>
      <CardContent className="p-6">
        <div className="text-center">
          <BarChart3 className="w-12 h-12 mx-auto mb-4 text-blue-600 animate-pulse" />
          <h3 className="text-lg font-semibold mb-2">Menganalisis Lokasi</h3>
          <p className="text-gray-600 mb-4">Sedang memproses data demografis dan kompetitor...</p>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div className="bg-blue-600 h-2 rounded-full animate-pulse" style={{ width: '60%' }}></div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}

// Heatmap loading state
export function HeatmapLoading() {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-center p-8 bg-gray-50 rounded-lg">
        <div className="text-center">
          <Zap className="w-12 h-12 mx-auto mb-4 text-orange-500 animate-pulse" />
          <h3 className="text-lg font-semibold mb-2">Memuat Heatmap</h3>
          <p className="text-gray-600">Mengambil data area terbaik...</p>
        </div>
      </div>
      
      {/* Top areas skeleton */}
      <div className="space-y-2">
        {[1, 2, 3, 4, 5].map((i) => (
          <div key={i} className="animate-pulse">
            <div className="h-16 bg-gray-200 rounded-lg"></div>
          </div>
        ))}
      </div>
    </div>
  )
}

// Multi-branch loading state
export function MultiBranchLoading() {
  return (
    <Card>
      <CardContent className="p-6">
        <div className="text-center">
          <Users className="w-12 h-12 mx-auto mb-4 text-green-600 animate-pulse" />
          <h3 className="text-lg font-semibold mb-2">Mengoptimalkan Lokasi Cabang</h3>
          <p className="text-gray-600 mb-4">Mencari kombinasi lokasi terbaik untuk cabang Anda...</p>
          
          {/* Progress steps */}
          <div className="space-y-2 text-sm text-left">
            <div className="flex items-center">
              <div className="w-2 h-2 bg-green-500 rounded-full mr-2"></div>
              <span className="text-gray-600">Menganalisis area potensial</span>
            </div>
            <div className="flex items-center">
              <div className="w-2 h-2 bg-blue-500 rounded-full mr-2 animate-pulse"></div>
              <span className="text-gray-600">Menghitung jarak optimal</span>
            </div>
            <div className="flex items-center">
              <div className="w-2 h-2 bg-gray-300 rounded-full mr-2"></div>
              <span className="text-gray-400">Menyusun rekomendasi</span>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}

// Progress bar component
interface ProgressBarProps {
  progress: number
  label?: string
  className?: string
}

export function ProgressBar({ progress, label, className }: ProgressBarProps) {
  return (
    <div className={cn('w-full', className)}>
      {label && (
        <div className="flex justify-between text-sm mb-1">
          <span className="text-gray-600">{label}</span>
          <span className="text-gray-600">{Math.round(progress)}%</span>
        </div>
      )}
      <div className="w-full bg-gray-200 rounded-full h-2">
        <div 
          className="bg-blue-600 h-2 rounded-full transition-all duration-300 ease-out"
          style={{ width: `${Math.min(100, Math.max(0, progress))}%` }}
        ></div>
      </div>
    </div>
  )
}

// Inline loading text
interface InlineLoadingProps {
  text?: string
  className?: string
}

export function InlineLoading({ text = "Memuat...", className }: InlineLoadingProps) {
  return (
    <div className={cn('flex items-center text-gray-600', className)}>
      <LoadingSpinner size="sm" className="mr-2" />
      <span className="text-sm">{text}</span>
    </div>
  )
}

// Loading overlay
interface LoadingOverlayProps {
  show: boolean
  message?: string
  className?: string
}

export function LoadingOverlay({ show, message = "Memproses...", className }: LoadingOverlayProps) {
  if (!show) return null

  return (
    <div className={cn(
      'absolute inset-0 bg-white/80 backdrop-blur-sm flex items-center justify-center z-50',
      className
    )}>
      <div className="text-center">
        <LoadingSpinner size="lg" className="mx-auto mb-4 text-blue-600" />
        <p className="text-gray-700 font-medium">{message}</p>
      </div>
    </div>
  )
}