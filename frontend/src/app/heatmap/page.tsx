"use client"

import { MainLayout } from "@/components/layout/main-layout"
import { MapContainer } from "@/components/maps/map-container"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { useLocationStore } from "@/stores/location-store"
import { BUSINESS_CATEGORIES } from "@/lib/api"

export default function HeatmapPage() {
  const { selectedCategory, setSelectedCategory } = useLocationStore()

  return (
    <MainLayout showFooter={false}>
      <div className="container mx-auto p-4 h-[calc(100vh-3.5rem)]">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-4 h-full">
          {/* Map Section */}
          <div className="lg:col-span-3 h-full">
            <Card className="h-full">
              <CardHeader>
                <CardTitle>Peta Peluang Bisnis</CardTitle>
                <CardDescription>
                  Visualisasi area dengan potensi terbaik untuk kategori bisnis yang dipilih
                </CardDescription>
              </CardHeader>
              <CardContent className="h-[calc(100%-5rem)]">
                <MapContainer
                  mode="heatmap"
                  className="h-full"
                />
              </CardContent>
            </Card>
          </div>

          {/* Controls Panel */}
          <div className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Pengaturan</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Kategori Bisnis</label>
                  <Select value={selectedCategory} onValueChange={setSelectedCategory}>
                    <SelectTrigger>
                      <SelectValue placeholder="Pilih kategori bisnis" />
                    </SelectTrigger>
                    <SelectContent>
                      {BUSINESS_CATEGORIES.map((category) => (
                        <SelectItem key={category.value} value={category.value}>
                          {category.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              </CardContent>
            </Card>

            {/* Top Areas will be shown here in later tasks */}
            <Card>
              <CardHeader>
                <CardTitle>Area Terbaik</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-muted-foreground">
                  Pilih kategori bisnis untuk melihat area dengan potensi terbaik
                </p>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </MainLayout>
  )
}