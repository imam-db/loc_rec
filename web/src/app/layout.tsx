import type { Metadata } from "next"
import "maplibre-gl/dist/maplibre-gl.css"
import { Providers } from "@/components/Providers"
import "./globals.css"

export const metadata: Metadata = {
  title: "Prospek Lokasi Usaha",
  description: "Skor prospek lokasi usaha per area kecil, dari data terbuka.",
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="id">
      <body>
        <Providers>{children}</Providers>
      </body>
    </html>
  )
}
