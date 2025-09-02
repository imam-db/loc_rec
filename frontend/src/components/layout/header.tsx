"use client"

import { useState } from "react"
import Link from "next/link"
import { Menu, X, MapPin, User, LogOut } from "lucide-react"
import { Button } from "@/components/ui/button"
import { SubscriptionStatus } from "@/components/features/auth/subscription-status"
import { useAuthStore } from "@/stores/auth-store"
import { useAuth } from "@/hooks/use-auth"

export function Header() {
  const [isMenuOpen, setIsMenuOpen] = useState(false)
  const { user, isAuthenticated } = useAuthStore()
  const { logoutUser } = useAuth()

  const handleLogout = async () => {
    await logoutUser()
    setIsMenuOpen(false)
  }

  return (
    <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="container flex h-14 items-center">
        {/* Logo */}
        <Link href={isAuthenticated ? "/dashboard" : "/"} className="flex items-center space-x-2">
          <MapPin className="h-6 w-6 text-primary" />
          <span className="hidden font-bold sm:inline-block">
            Location Intelligence
          </span>
          <span className="font-bold sm:hidden">LI</span>
        </Link>

        {/* Desktop Navigation */}
        <nav className="hidden md:flex md:items-center md:space-x-6 md:ml-6">
          {isAuthenticated ? (
            <>
              <Link
                href="/dashboard"
                className="text-sm font-medium transition-colors hover:text-primary"
              >
                Dashboard
              </Link>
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
            </>
          ) : (
            <>
              <Link
                href="/analysis"
                className="text-sm font-medium transition-colors hover:text-primary"
              >
                Try Demo
              </Link>
            </>
          )}
        </nav>

        {/* Right side */}
        <div className="flex flex-1 items-center justify-end space-x-4">
          {isAuthenticated && user ? (
            <>
              {/* Subscription Status - Desktop */}
              <div className="hidden lg:block">
                <SubscriptionStatus compact />
              </div>
              
              {/* User Menu - Desktop */}
              <div className="hidden md:flex md:items-center md:space-x-2">
                <span className="text-sm text-muted-foreground">
                  {user.full_name || user.email}
                </span>
                <Button variant="ghost" size="sm" asChild>
                  <Link href="/profile">
                    <User className="h-4 w-4 mr-1" />
                    Profile
                  </Link>
                </Button>
                <Button variant="ghost" size="sm" onClick={handleLogout}>
                  <LogOut className="h-4 w-4 mr-1" />
                  Logout
                </Button>
              </div>
            </>
          ) : (
            /* Guest Auth Buttons - Desktop */
            <div className="hidden md:flex md:items-center md:space-x-2">
              <Button variant="ghost" size="sm" asChild>
                <Link href="/auth/login">Masuk</Link>
              </Button>
              <Button size="sm" asChild>
                <Link href="/auth/register">Daftar</Link>
              </Button>
            </div>
          )}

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
            {isAuthenticated ? (
              <>
                {/* User Info */}
                {user && (
                  <div className="pb-3 border-b">
                    <p className="text-sm font-medium">{user.full_name || user.email}</p>
                    <div className="mt-2">
                      <SubscriptionStatus compact />
                    </div>
                  </div>
                )}
                
                {/* Authenticated Navigation */}
                <Link
                  href="/dashboard"
                  className="block text-sm font-medium transition-colors hover:text-primary"
                  onClick={() => setIsMenuOpen(false)}
                >
                  Dashboard
                </Link>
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
                
                {/* User Actions */}
                <div className="pt-3 border-t space-y-2">
                  <Button variant="ghost" size="sm" className="w-full justify-start" asChild>
                    <Link href="/profile" onClick={() => setIsMenuOpen(false)}>
                      <User className="h-4 w-4 mr-2" />
                      Profile Settings
                    </Link>
                  </Button>
                  <Button variant="ghost" size="sm" className="w-full justify-start" onClick={handleLogout}>
                    <LogOut className="h-4 w-4 mr-2" />
                    Logout
                  </Button>
                </div>
              </>
            ) : (
              <>
                {/* Guest Navigation */}
                <Link
                  href="/analysis"
                  className="block text-sm font-medium transition-colors hover:text-primary"
                  onClick={() => setIsMenuOpen(false)}
                >
                  Try Demo
                </Link>
                
                {/* Guest Auth Actions */}
                <div className="pt-3 border-t space-y-2">
                  <Button variant="ghost" size="sm" className="w-full justify-start" asChild>
                    <Link href="/auth/login" onClick={() => setIsMenuOpen(false)}>
                      Masuk
                    </Link>
                  </Button>
                  <Button size="sm" className="w-full" asChild>
                    <Link href="/auth/register" onClick={() => setIsMenuOpen(false)}>
                      Daftar
                    </Link>
                  </Button>
                </div>
              </>
            )}
          </nav>
        </div>
      )}
    </header>
  )
}