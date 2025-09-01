import Link from "next/link"
import { MapPin, BarChart3, Users, Target, TrendingUp, Star, CheckCircle } from "lucide-react"
import { MainLayout } from "@/components/layout/main-layout"
import { Button } from "@/components/ui/button"
import { Card, CardDescription, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"

export default function Home() {
  return (
    <MainLayout>
      {/* Hero Section */}
      <section className="relative py-12 md:py-24 lg:py-32 bg-gradient-to-br from-primary/10 via-background to-secondary/10">
        <div className="container px-4 md:px-6">
          <div className="flex flex-col items-center space-y-4 text-center">
            <div className="space-y-2">
              <h1 className="text-3xl font-bold tracking-tighter sm:text-4xl md:text-5xl lg:text-6xl/none">
                Google Maps untuk{" "}
                <span className="text-primary">Peluang Usaha</span>
              </h1>
              <p className="mx-auto max-w-[700px] text-gray-500 md:text-xl dark:text-gray-400">
                Temukan lokasi terbaik untuk bisnis Anda di Surabaya dengan analisis data yang akurat dan mudah dipahami.
              </p>
            </div>
            <div className="space-x-4">
              <Button asChild size="lg">
                <Link href="/analysis">
                  Mulai Analisis
                </Link>
              </Button>
              <Button variant="outline" size="lg" asChild>
                <Link href="/heatmap">
                  Lihat Peta Peluang
                </Link>
              </Button>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-12 md:py-24 lg:py-32">
        <div className="container px-4 md:px-6">
          <div className="flex flex-col items-center justify-center space-y-4 text-center">
            <div className="space-y-2">
              <h2 className="text-3xl font-bold tracking-tighter sm:text-5xl">
                Fitur Unggulan
              </h2>
              <p className="max-w-[900px] text-gray-500 md:text-xl/relaxed lg:text-base/relaxed xl:text-xl/relaxed dark:text-gray-400">
                Dapatkan insight mendalam tentang potensi lokasi bisnis dengan teknologi analisis spasial terdepan.
              </p>
            </div>
          </div>
          <div className="mx-auto grid max-w-5xl items-center gap-6 py-12 lg:grid-cols-2 lg:gap-12">
            <div className="grid gap-6">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <MapPin className="h-5 w-5 text-primary" />
                    Analisis Lokasi Instan
                  </CardTitle>
                  <CardDescription>
                    Klik pada peta dan dapatkan skor prospek 0-100 dalam hitungan detik
                  </CardDescription>
                </CardHeader>
              </Card>
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <BarChart3 className="h-5 w-5 text-primary" />
                    Peta Peluang Interaktif
                  </CardTitle>
                  <CardDescription>
                    Visualisasi heatmap untuk melihat area dengan potensi terbaik
                  </CardDescription>
                </CardHeader>
              </Card>
            </div>
            <div className="grid gap-6">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Users className="h-5 w-5 text-primary" />
                    Perbandingan Multi-Lokasi
                  </CardTitle>
                  <CardDescription>
                    Bandingkan hingga 3 lokasi sekaligus untuk keputusan yang tepat
                  </CardDescription>
                </CardHeader>
              </Card>
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Target className="h-5 w-5 text-primary" />
                    Optimasi Multi-Cabang
                  </CardTitle>
                  <CardDescription>
                    Rencanakan distribusi cabang optimal tanpa saling kanibal
                  </CardDescription>
                </CardHeader>
              </Card>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-12 md:py-24 lg:py-32 bg-gray-50 dark:bg-gray-900">
        <div className="container px-4 md:px-6">
          <div className="flex flex-col items-center justify-center space-y-4 text-center">
            <div className="space-y-2">
              <h2 className="text-3xl font-bold tracking-tighter md:text-4xl">
                Siap Memulai Bisnis Anda?
              </h2>
              <p className="mx-auto max-w-[600px] text-gray-500 md:text-xl dark:text-gray-400">
                Bergabung dengan ribuan pengusaha yang sudah merasakan manfaat analisis lokasi yang akurat.
              </p>
            </div>
            <div className="space-x-4">
              <Button size="lg" asChild>
                <Link href="/register">
                  Daftar Gratis
                </Link>
              </Button>
              <Button variant="outline" size="lg" asChild>
                <Link href="/pricing">
                  Lihat Harga
                </Link>
              </Button>
            </div>
          </div>
        </div>
      </section>
    </MainLayout>
  )
}