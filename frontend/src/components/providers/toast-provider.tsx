"use client"

import { ToastProvider, ToastViewport } from "@/components/ui/toast"

interface ToastProviderWrapperProps {
  children: React.ReactNode
}

export function ToastProviderWrapper({ children }: ToastProviderWrapperProps) {
  return (
    <ToastProvider>
      {children}
      <ToastViewport />
    </ToastProvider>
  )
}