"use client"

import React, { useState, useEffect } from 'react'
import { CheckCircle, AlertTriangle, Info, X, Download, Share2, Save } from 'lucide-react'
import { toast } from '@/hooks/use-toast'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { cn } from '@/lib/utils'

// Success notification types
export type NotificationType = 'success' | 'error' | 'warning' | 'info'

interface NotificationConfig {
  title: string
  description?: string
  type: NotificationType
  duration?: number
  action?: {
    label: string
    onClick: () => void
  }
}

// Success notifications for different actions
export const successNotifications = {
  locationAnalyzed: (locationName?: string) => ({
    title: "Analisis Selesai",
    description: locationName 
      ? `Analisis untuk ${locationName} berhasil diselesaikan`
      : "Analisis lokasi berhasil diselesaikan",
    type: 'success' as const,
  }),

  locationSaved: (locationName?: string) => ({
    title: "Lokasi Disimpan",
    description: locationName 
      ? `${locationName} telah disimpan ke daftar favorit Anda`
      : "Lokasi berhasil disimpan",
    type: 'success' as const,
  }),

  comparisonCompleted: (count: number) => ({
    title: "Perbandingan Selesai",
    description: `Perbandingan ${count} lokasi berhasil diselesaikan`,
    type: 'success' as const,
  }),

  multiBranchOptimized: (branchCount: number) => ({
    title: "Optimasi Cabang Selesai",
    description: `Rekomendasi ${branchCount} lokasi cabang berhasil dibuat`,
    type: 'success' as const,
  }),

  heatmapLoaded: (category: string) => ({
    title: "Heatmap Dimuat",
    description: `Peta panas untuk kategori ${category} berhasil dimuat`,
    type: 'success' as const,
  }),

  profileUpdated: () => ({
    title: "Profil Diperbarui",
    description: "Informasi profil Anda berhasil diperbarui",
    type: 'success' as const,
  }),

  dataExported: (format: string) => ({
    title: "Data Diekspor",
    description: `Data berhasil diekspor dalam format ${format}`,
    type: 'success' as const,
    action: {
      label: "Unduh",
      onClick: () => {
        // This would be handled by the calling component
      }
    }
  }),

  reportGenerated: () => ({
    title: "Laporan Dibuat",
    description: "Laporan analisis berhasil dibuat dan siap diunduh",
    type: 'success' as const,
  }),
}

// Error notifications
export const errorNotifications = {
  locationNotFound: () => ({
    title: "Lokasi Tidak Ditemukan",
    description: "Lokasi yang Anda pilih tidak dapat dianalisis. Silakan pilih lokasi lain.",
    type: 'error' as const,
  }),

  analysisTimeout: () => ({
    title: "Analisis Timeout",
    description: "Analisis memakan waktu terlalu lama. Silakan coba lagi.",
    type: 'error' as const,
  }),

  quotaExceeded: () => ({
    title: "Kuota Habis",
    description: "Anda telah mencapai batas analisis bulanan. Upgrade akun untuk melanjutkan.",
    type: 'warning' as const,
    action: {
      label: "Upgrade",
      onClick: () => {
        window.location.href = '/pricing'
      }
    }
  }),

  networkError: () => ({
    title: "Masalah Koneksi",
    description: "Tidak dapat terhubung ke server. Periksa koneksi internet Anda.",
    type: 'error' as const,
  }),

  serverError: () => ({
    title: "Kesalahan Server",
    description: "Terjadi masalah pada server. Tim kami sedang menangani masalah ini.",
    type: 'error' as const,
  }),

  invalidLocation: () => ({
    title: "Lokasi Tidak Valid",
    description: "Koordinat yang dipilih berada di luar area yang didukung.",
    type: 'warning' as const,
  }),

  saveError: () => ({
    title: "Gagal Menyimpan",
    description: "Data tidak dapat disimpan. Silakan coba lagi.",
    type: 'error' as const,
  }),
}

// Warning notifications
export const warningNotifications = {
  lowAccuracy: (accuracy: number) => ({
    title: "Akurasi Rendah",
    description: `Analisis ini memiliki tingkat akurasi ${accuracy}%. Gunakan dengan hati-hati.`,
    type: 'warning' as const,
  }),

  limitedData: () => ({
    title: "Data Terbatas",
    description: "Data untuk area ini terbatas. Hasil mungkin kurang akurat.",
    type: 'warning' as const,
  }),

  highCompetition: () => ({
    title: "Kompetisi Tinggi",
    description: "Area ini memiliki tingkat kompetisi yang sangat tinggi.",
    type: 'warning' as const,
  }),

  sessionExpiring: (minutes: number) => ({
    title: "Sesi Akan Berakhir",
    description: `Sesi Anda akan berakhir dalam ${minutes} menit. Simpan pekerjaan Anda.`,
    type: 'warning' as const,
  }),
}

// Info notifications
export const infoNotifications = {
  newFeature: (feature: string) => ({
    title: "Fitur Baru",
    description: `Fitur ${feature} sekarang tersedia! Coba sekarang.`,
    type: 'info' as const,
  }),

  dataUpdated: () => ({
    title: "Data Diperbarui",
    description: "Data demografis telah diperbarui dengan informasi terbaru.",
    type: 'info' as const,
  }),

  maintenanceScheduled: (date: string) => ({
    title: "Pemeliharaan Terjadwal",
    description: `Sistem akan menjalani pemeliharaan pada ${date}.`,
    type: 'info' as const,
  }),

  tipOfTheDay: (tip: string) => ({
    title: "Tips Hari Ini",
    description: tip,
    type: 'info' as const,
  }),
}

// Notification helper function
export function showNotification(config: NotificationConfig) {
  const getIcon = () => {
    switch (config.type) {
      case 'success':
        return '✅'
      case 'error':
        return '❌'
      case 'warning':
        return '⚠️'
      case 'info':
        return 'ℹ️'
    }
  }

  const getVariant = () => {
    switch (config.type) {
      case 'success':
        return 'default'
      case 'error':
        return 'destructive'
      case 'warning':
        return 'destructive'
      case 'info':
        return 'default'
    }
  }

  return toast({
    title: `${getIcon()} ${config.title}`,
    description: config.description,
    variant: getVariant() as any,
    duration: config.duration || 5000,
    action: config.action ? (
      <Button variant="outline" size="sm" onClick={config.action.onClick}>
        {config.action.label}
      </Button>
    ) : undefined,
  })
}

// Confirmation dialog component
interface ConfirmationDialogProps {
  isOpen: boolean
  onClose: () => void
  onConfirm: () => void
  title: string
  description: string
  confirmText?: string
  cancelText?: string
  variant?: 'default' | 'destructive'
}

export function ConfirmationDialog({
  isOpen,
  onClose,
  onConfirm,
  title,
  description,
  confirmText = "Konfirmasi",
  cancelText = "Batal",
  variant = 'default'
}: ConfirmationDialogProps) {
  if (!isOpen) return null

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <Card className="w-full max-w-md">
        <CardContent className="p-6">
          <div className="flex items-start space-x-3">
            <div className={cn(
              'w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0',
              variant === 'destructive' ? 'bg-red-100' : 'bg-blue-100'
            )}>
              {variant === 'destructive' ? (
                <AlertTriangle className="w-5 h-5 text-red-600" />
              ) : (
                <Info className="w-5 h-5 text-blue-600" />
              )}
            </div>
            
            <div className="flex-1">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                {title}
              </h3>
              <p className="text-gray-600 mb-6">
                {description}
              </p>
              
              <div className="flex space-x-3 justify-end">
                <Button variant="outline" onClick={onClose}>
                  {cancelText}
                </Button>
                <Button 
                  variant={variant === 'destructive' ? 'destructive' : 'default'}
                  onClick={() => {
                    onConfirm()
                    onClose()
                  }}
                >
                  {confirmText}
                </Button>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

// Hook for confirmation dialogs
export function useConfirmation() {
  const [dialog, setDialog] = useState<{
    isOpen: boolean
    title: string
    description: string
    onConfirm: () => void
    confirmText?: string
    cancelText?: string
    variant?: 'default' | 'destructive'
  }>({
    isOpen: false,
    title: '',
    description: '',
    onConfirm: () => {},
  })

  const confirm = (config: Omit<typeof dialog, 'isOpen'>) => {
    return new Promise<boolean>((resolve) => {
      setDialog({
        ...config,
        isOpen: true,
        onConfirm: () => {
          config.onConfirm()
          resolve(true)
        },
      })
    })
  }

  const close = () => {
    setDialog(prev => ({ ...prev, isOpen: false }))
  }

  const ConfirmationComponent = () => (
    <ConfirmationDialog
      {...dialog}
      onClose={close}
    />
  )

  return {
    confirm,
    ConfirmationComponent,
  }
}

// Progress notification for long operations
export function showProgressNotification(
  title: string,
  steps: string[],
  onComplete?: () => void
) {
  let currentStep = 0
  const toastId = toast({
    title,
    description: steps[0],
    duration: Infinity,
  })

  const updateProgress = () => {
    currentStep++
    if (currentStep < steps.length) {
      toastId.update({
        title,
        description: steps[currentStep],
      })
    } else {
      toastId.dismiss()
      if (onComplete) {
        onComplete()
      }
    }
  }

  return { updateProgress, dismiss: toastId.dismiss }
}

// Batch notification for multiple operations
export function showBatchNotification(
  operations: Array<{ name: string; status: 'pending' | 'success' | 'error' }>
) {
  const completed = operations.filter(op => op.status !== 'pending').length
  const total = operations.length
  const failed = operations.filter(op => op.status === 'error').length

  if (completed === total) {
    if (failed === 0) {
      showNotification({
        title: "Semua Operasi Selesai",
        description: `${total} operasi berhasil diselesaikan`,
        type: 'success',
      })
    } else {
      showNotification({
        title: "Operasi Selesai dengan Kesalahan",
        description: `${total - failed} berhasil, ${failed} gagal`,
        type: 'warning',
      })
    }
  } else {
    showNotification({
      title: "Memproses Operasi",
      description: `${completed}/${total} operasi selesai`,
      type: 'info',
    })
  }
}