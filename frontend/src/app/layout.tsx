import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'
import { QueryProvider } from '@/components/providers/query-provider'
import { ToastProviderWrapper } from '@/components/providers/toast-provider'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: 'Location Intelligence App',
  description: 'Google Maps untuk peluang usaha - Location Intelligence App untuk menentukan prospek usaha di Surabaya',
  keywords: 'location intelligence, business location, surabaya, UMKM, franchise, analisis lokasi',
  authors: [{ name: 'Location Intelligence Team' }],
}

export const viewport = {
  width: 'device-width',
  initialScale: 1,
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="id" suppressHydrationWarning>
      <body className={inter.className}>
        <QueryProvider>
          <ToastProviderWrapper>
            {children}
          </ToastProviderWrapper>
        </QueryProvider>
      </body>
    </html>
  )
}