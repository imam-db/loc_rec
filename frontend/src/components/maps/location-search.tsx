"use client"

import { useState, useRef, useEffect } from "react"
import { Search, MapPin, Loader2 } from "lucide-react"
import { Input } from "@/components/ui/input"
// import { Button } from "@/components/ui/button" // Unused import
import { Card, CardContent } from "@/components/ui/card"
import { cn } from "@/lib/utils"

interface SearchResult {
  id: string
  display_name: string
  lat: number
  lon: number
  type: string
}

interface LocationSearchProps {
  onLocationSelect: (lat: number, lon: number, address: string) => void
  placeholder?: string
  className?: string
}

export function LocationSearch({
  onLocationSelect,
  placeholder = "Cari alamat atau tempat...",
  className
}: LocationSearchProps) {
  const [query, setQuery] = useState("")
  const [results, setResults] = useState<SearchResult[]>([])
  const [isSearching, setIsSearching] = useState(false)
  const [showResults, setShowResults] = useState(false)
  const searchTimeoutRef = useRef<NodeJS.Timeout>()
  const resultsRef = useRef<HTMLDivElement>(null)

  // Debounced search function
  const performSearch = async (searchQuery: string) => {
    if (searchQuery.length < 3) {
      setResults([])
      setShowResults(false)
      return
    }

    setIsSearching(true)
    
    try {
      // Using Nominatim API for geocoding (free OpenStreetMap service)
      // Enhanced search with better Surabaya context
      const searchQueries = [
        `${searchQuery}, Surabaya, Jawa Timur, Indonesia`,
        `${searchQuery}, Surabaya`,
        searchQuery
      ]
      
      let response
      let data = []
      
      // Try different search queries for better results
      for (const query of searchQueries) {
        response = await fetch(
          `https://nominatim.openstreetmap.org/search?` +
          new URLSearchParams({
            q: query,
            format: 'json',
            limit: '8',
            countrycodes: 'id',
            addressdetails: '1',
            bounded: '1',
            viewbox: '112.5,-7.5,113.0,-7.0', // Surabaya bounding box
            extratags: '1',
            namedetails: '1'
          })
        )
        
        if (response.ok) {
          const queryData = await response.json()
          if (queryData.length > 0) {
            data = queryData
            break
          }
        }
      }

      if (data.length > 0) {
        const searchResults: SearchResult[] = data
          .filter((item: any) => {
            // Filter results to ensure they're within Surabaya bounds
            const lat = parseFloat(item.lat)
            const lon = parseFloat(item.lon)
            return lat >= -7.5 && lat <= -7.0 && lon >= 112.5 && lon <= 113.0
          })
          .map((item: any) => ({
            id: item.place_id,
            display_name: item.display_name,
            lat: parseFloat(item.lat),
            lon: parseFloat(item.lon),
            type: item.type || item.class || 'location'
          }))
          .slice(0, 5) // Limit to top 5 results
        
        setResults(searchResults)
        setShowResults(searchResults.length > 0)
      } else {
        setResults([])
        setShowResults(false)
      }
    } catch (error) {
      console.error('Search error:', error)
      setResults([])
      setShowResults(false)
      
      // Show error state briefly
      setTimeout(() => {
        setResults([{
          id: 'error',
          display_name: 'Terjadi kesalahan saat mencari. Coba lagi.',
          lat: 0,
          lon: 0,
          type: 'error'
        }])
        setShowResults(true)
        
        setTimeout(() => {
          setResults([])
          setShowResults(false)
        }, 3000)
      }, 100)
    } finally {
      setIsSearching(false)
    }
  }

  // Handle input change with debouncing
  const handleInputChange = (value: string) => {
    setQuery(value)
    
    if (searchTimeoutRef.current) {
      clearTimeout(searchTimeoutRef.current)
    }
    
    searchTimeoutRef.current = setTimeout(() => {
      performSearch(value)
    }, 500)
  }

  // Handle result selection
  const handleResultSelect = (result: SearchResult) => {
    setQuery(result.display_name.split(',')[0]) // Use first part as display
    setShowResults(false)
    onLocationSelect(result.lat, result.lon, result.display_name)
  }

  // Handle click outside to close results
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (resultsRef.current && !resultsRef.current.contains(event.target as Node)) {
        setShowResults(false)
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  // Cleanup timeout on unmount
  useEffect(() => {
    return () => {
      if (searchTimeoutRef.current) {
        clearTimeout(searchTimeoutRef.current)
      }
    }
  }, [])

  return (
    <div className={cn("relative w-full", className)} ref={resultsRef}>
      <div className="relative">
        <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
        <Input
          type="text"
          placeholder={placeholder}
          value={query}
          onChange={(e) => handleInputChange(e.target.value)}
          onFocus={() => results.length > 0 && setShowResults(true)}
          className="pl-10 pr-10"
        />
        {isSearching && (
          <Loader2 className="absolute right-3 top-1/2 transform -translate-y-1/2 h-4 w-4 animate-spin text-muted-foreground" />
        )}
      </div>

      {showResults && results.length > 0 && (
        <Card className="absolute top-full left-0 right-0 mt-1 z-50 shadow-lg">
          <CardContent className="p-0">
            <div className="max-h-60 overflow-y-auto">
              {results.map((result) => (
                <button
                  key={result.id}
                  onClick={() => result.type !== 'error' && handleResultSelect(result)}
                  disabled={result.type === 'error'}
                  className={cn(
                    "w-full text-left p-3 transition-colors border-b border-border last:border-b-0 flex items-start space-x-3 touch-manipulation",
                    result.type === 'error' 
                      ? "bg-red-50 text-red-700 cursor-not-allowed" 
                      : "hover:bg-muted active:bg-muted/80"
                  )}
                >
                  <MapPin className={cn(
                    "h-4 w-4 mt-0.5 flex-shrink-0",
                    result.type === 'error' ? "text-red-500" : "text-muted-foreground"
                  )} />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium truncate">
                      {result.display_name.split(',')[0]}
                    </p>
                    {result.type !== 'error' && (
                      <p className="text-xs text-muted-foreground truncate">
                        {result.display_name.split(',').slice(1, 3).join(', ')}
                      </p>
                    )}
                  </div>
                </button>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {showResults && results.length === 0 && !isSearching && query.length >= 3 && (
        <Card className="absolute top-full left-0 right-0 mt-1 z-50 shadow-lg">
          <CardContent className="p-3">
            <p className="text-sm text-muted-foreground text-center">
              Tidak ada hasil ditemukan untuk &quot;{query}&quot;
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  )
}