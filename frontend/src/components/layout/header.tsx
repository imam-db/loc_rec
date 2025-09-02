"use client"

import { useState } from "react"
import Link from "next/link"
import { Menu, X, MapPin } from "lucide-react"
import { Button } from "@/components/ui/button"

export function Header() {
  const [isMenuOpen, setIsMenuOpen] = useState(false)

  return (
    <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="container flex h-14 items-center">
        {/* Logo */}
        <Link href="/" className="flex items-center space-x-2">
          <MapPin className="h-6 w-6 text-primary" />
          <span className="hidden font-bold sm:inline-block">
            Location Intelligence
          </span>
          <span className="font-bold sm:hidden">LI</span>
        </Link>

        {/* Desktop Navigation */}
        <nav className="hidden md:flex md:items-center md:space-x-6 md:ml-6">
          <Link
            href="/analysis"
            className="text-sm font-medium transition-colors hover:text-primary"
          >
            Analisis Lokasi
          </Link>
          <Link
            href="/heatmap"
            className="text-sm font-medium transition-colors hover:text-primary"
          >
            Peta Peluang
          </Link>
          <Link
            href="/comparison"
            className="text-sm font-medium transition-colors hover:text-primary"
          >
            Bandingkan
          </Link>
          <Link
            href="/multi-branch"
            className="text-sm font-medium transition-colors hover:text-primary"
          >
            Multi Cabang
          </Link>
          <Link
            href="/business-recommendation"
            className="text-sm font-medium transition-colors hover:text-primary"
          >
            Rekomendasi
          </Link>
        </nav>

        {/* Right side */}
        <div className="flex flex-1 items-center justify-end space-x-4">
          {/* Desktop Auth Buttons */}
          <div className="hidden md:flex md:items-center md:space-x-2">
            <Button variant="ghost" size="sm" asChild>
              <Link href="/login">Masuk</Link>
            </Button>
            <Button size="sm" asChild>
              <Link href="/register">Daftar</Link>
            </Button>
          </div>

          {/* Mobile Menu Button */}
          <Button
            variant="ghost"
            size="icon"
            className="md:hidden"
            onClick={() => setIsMenuOpen(!isMenuOpen)}
          >
            {isMenuOpen ? (
              <X className="h-5 w-5" />
            ) : (
              <Menu className="h-5 w-5" />
            )}
          </Button>
        </div>
      </div>

      {/* Mobile Navigation */}
      {isMenuOpen && (
        <div className="border-t md:hidden">
          <nav className="container py-4 space-y-3">
            <Link
              href="/analysis"
              className="block text-sm font-medium transition-colors hover:text-primary"
              onClick={() => setIsMenuOpen(false)}
            >
              Analisis Lokasi
            </Link>
            <Link
              href="/heatmap"
              className="block text-sm font-medium transition-colors hover:text-primary"
              onClick={() => setIsMenuOpen(false)}
            >
              Peta Peluang
            </Link>
            <Link
              href="/comparison"
              className="block text-sm font-medium transition-colors hover:text-primary"
              onClick={() => setIsMenuOpen(false)}
            >
              Bandingkan
            </Link>
            <Link
              href="/multi-branch"
              className="block text-sm font-medium transition-colors hover:text-primary"
              onClick={() => setIsMenuOpen(false)}
            >
              Multi Cabang
            </Link>
            <Link
              href="/business-recommendation"
              className="block text-sm font-medium transition-colors hover:text-primary"
              onClick={() => setIsMenuOpen(false)}
            >
              Rekomendasi
            </Link>
            <div className="pt-3 border-t space-y-2">
              <Button variant="ghost" size="sm" className="w-full justify-start" asChild>
                <Link href="/login" onClick={() => setIsMenuOpen(false)}>
                  Masuk
                </Link>
              </Button>
              <Button size="sm" className="w-full" asChild>
                <Link href="/register" onClick={() => setIsMenuOpen(false)}>
                  Daftar
                </Link>
              </Button>
            </div>
          </nav>
        </div>
      )}
    </header>
  )
}