'use client'

import React from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { 
  Download, 
  FileText, 
  Share2,
  Copy,
  CheckCircle2
} from 'lucide-react'
import { LocationComparison, BranchLocation, BusinessRecommendation } from '@/types'

interface ExportResultsProps {
  data: {
    type: 'comparison' | 'multi-branch' | 'business-recommendation'
    comparisons?: LocationComparison[]
    branches?: BranchLocation[]
    recommendations?: BusinessRecommendation[]
    summary?: string
    metadata?: Record<string, any>
  }
  title?: string
}

export function ExportResults({ data, title = 'Hasil Analisis' }: ExportResultsProps) {
  const [copied, setCopied] = React.useState(false)

  const generateTextReport = () => {
    const timestamp = new Date().toLocaleString('id-ID')
    let report = `${title}\n`
    report += `Tanggal: ${timestamp}\n`
    report += `${'='.repeat(50)}\n\n`

    if (data.type === 'comparison' && data.comparisons) {
      report += `PERBANDINGAN LOKASI\n\n`
      
      data.comparisons.forEach((comp, index) => {
        report += `${index + 1}. ${comp.location.name || `Lokasi ${index + 1}`}\n`
        report += `   Koordinat: ${comp.location.lat.toFixed(4)}, ${comp.location.lon.toFixed(4)}\n`
        report += `   Skor: ${comp.score}/100\n`
        report += `   Confidence: ${Math.round(comp.confidence * 100)}%\n`
        
        report += `   Keunggulan:\n`
        comp.pros.forEach(pro => report += `   - ${pro}\n`)
        
        report += `   Kelemahan:\n`
        comp.cons.forEach(con => report += `   - ${con}\n`)
        
        report += `   Rekomendasi: ${comp.recommendation}\n\n`
      })
    }

    if (data.type === 'multi-branch' && data.branches) {
      report += `OPTIMASI MULTI-CABANG\n\n`
      report += `Total Cabang: ${data.branches.length}\n`
      
      if (data.summary) {
        report += `Ringkasan: ${data.summary}\n\n`
      }
      
      report += `DAFTAR CABANG:\n`
      data.branches.forEach((branch) => {
        report += `${branch.branch_number}. ${branch.area_name}\n`
        report += `   Koordinat: ${branch.lat.toFixed(4)}, ${branch.lon.toFixed(4)}\n`
        report += `   Skor: ${branch.score.toFixed(1)}/100\n`
        report += `   Confidence: ${Math.round(branch.confidence * 100)}%\n`
        report += `   Alasan: ${branch.reasoning}\n`
        if (branch.distance_to_nearest) {
          report += `   Jarak ke cabang terdekat: ${branch.distance_to_nearest.toFixed(1)}km\n`
        }
        report += `\n`
      })
    }

    if (data.type === 'business-recommendation' && data.recommendations) {
      report += `REKOMENDASI USAHA\n\n`
      
      data.recommendations.forEach((rec, index) => {
        report += `${index + 1}. ${rec.category_name}\n`
        report += `   Suitability Score: ${rec.suitability_score.toFixed(0)}%\n`
        report += `   Modal Awal: Rp ${rec.estimated_startup_cost.toLocaleString('id-ID')}\n`
        report += `   Pendapatan Bulanan: Rp ${rec.estimated_monthly_revenue.toLocaleString('id-ID')}\n`
        report += `   ROI: ${rec.roi_months} bulan\n`
        report += `   Permintaan Pasar: ${rec.market_demand}\n`
        
        report += `   Faktor Kesuksesan:\n`
        rec.success_factors.forEach(factor => report += `   - ${factor}\n`)
        
        report += `   Risiko:\n`
        rec.risks.forEach(risk => report += `   - ${risk}\n`)
        
        report += `   Persyaratan Lokasi: ${rec.location_requirements}\n\n`
      })
    }

    report += `\n${'='.repeat(50)}\n`
    report += `Laporan dibuat oleh Location Intelligence App\n`
    report += `${timestamp}`

    return report
  }

  const generateCSVData = () => {
    if (data.type === 'comparison' && data.comparisons) {
      const headers = ['Nama Lokasi', 'Latitude', 'Longitude', 'Skor', 'Confidence', 'Rekomendasi']
      const rows = data.comparisons.map(comp => [
        comp.location.name || 'Unnamed',
        comp.location.lat.toString(),
        comp.location.lon.toString(),
        comp.score.toString(),
        (comp.confidence * 100).toFixed(1),
        comp.recommendation
      ])
      
      return [headers, ...rows].map(row => 
        row.map(cell => `"${cell.replace(/"/g, '""')}"`).join(',')
      ).join('\n')
    }

    if (data.type === 'multi-branch' && data.branches) {
      const headers = ['Cabang', 'Area', 'Latitude', 'Longitude', 'Skor', 'Confidence', 'Jarak ke Terdekat', 'Alasan']
      const rows = data.branches.map(branch => [
        branch.branch_number.toString(),
        branch.area_name,
        branch.lat.toString(),
        branch.lon.toString(),
        branch.score.toFixed(1),
        (branch.confidence * 100).toFixed(1),
        branch.distance_to_nearest?.toFixed(1) || 'N/A',
        branch.reasoning
      ])
      
      return [headers, ...rows].map(row => 
        row.map(cell => `"${cell.replace(/"/g, '""')}"`).join(',')
      ).join('\n')
    }

    if (data.type === 'business-recommendation' && data.recommendations) {
      const headers = ['Kategori', 'Suitability Score', 'Modal Awal', 'Pendapatan Bulanan', 'ROI (bulan)', 'Permintaan Pasar']
      const rows = data.recommendations.map(rec => [
        rec.category_name,
        rec.suitability_score.toFixed(1),
        rec.estimated_startup_cost.toString(),
        rec.estimated_monthly_revenue.toString(),
        rec.roi_months.toString(),
        rec.market_demand
      ])
      
      return [headers, ...rows].map(row => 
        row.map(cell => `"${cell.replace(/"/g, '""')}"`).join(',')
      ).join('\n')
    }

    return ''
  }

  const downloadFile = (content: string, filename: string, mimeType: string) => {
    const blob = new Blob([content], { type: mimeType })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = filename
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
  }

  const handleDownloadText = () => {
    const content = generateTextReport()
    const filename = `${title.replace(/\s+/g, '_')}_${new Date().toISOString().split('T')[0]}.txt`
    downloadFile(content, filename, 'text/plain')
  }

  const handleDownloadCSV = () => {
    const content = generateCSVData()
    if (!content) {
      alert('Data tidak dapat diekspor ke format CSV')
      return
    }
    const filename = `${title.replace(/\s+/g, '_')}_${new Date().toISOString().split('T')[0]}.csv`
    downloadFile(content, filename, 'text/csv')
  }

  const handleCopyToClipboard = async () => {
    try {
      const content = generateTextReport()
      await navigator.clipboard.writeText(content)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch (err) {
      console.error('Failed to copy to clipboard:', err)
      alert('Gagal menyalin ke clipboard')
    }
  }

  const handleShare = async () => {
    if (navigator.share) {
      try {
        await navigator.share({
          title: title,
          text: `Hasil analisis dari Location Intelligence App: ${title}`,
          url: window.location.href
        })
      } catch (err) {
        console.error('Error sharing:', err)
      }
    } else {
      // Fallback: copy URL to clipboard
      try {
        await navigator.clipboard.writeText(window.location.href)
        alert('Link telah disalin ke clipboard')
      } catch (err) {
        console.error('Failed to copy URL:', err)
        alert('Gagal menyalin link')
      }
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Download className="h-5 w-5" />
          Export Hasil Analisis
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {/* Download as Text */}
          <Button
            variant="outline"
            onClick={handleDownloadText}
            className="flex items-center gap-2"
          >
            <FileText className="h-4 w-4" />
            Download TXT
          </Button>

          {/* Download as CSV */}
          <Button
            variant="outline"
            onClick={handleDownloadCSV}
            className="flex items-center gap-2"
            disabled={!generateCSVData()}
          >
            <FileText className="h-4 w-4" />
            Download CSV
          </Button>

          {/* Copy to Clipboard */}
          <Button
            variant="outline"
            onClick={handleCopyToClipboard}
            className="flex items-center gap-2"
          >
            {copied ? (
              <>
                <CheckCircle2 className="h-4 w-4 text-green-600" />
                Tersalin!
              </>
            ) : (
              <>
                <Copy className="h-4 w-4" />
                Salin Teks
              </>
            )}
          </Button>

          {/* Share */}
          <Button
            variant="outline"
            onClick={handleShare}
            className="flex items-center gap-2"
          >
            <Share2 className="h-4 w-4" />
            Bagikan
          </Button>
        </div>

        {/* Export Info */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
          <div className="text-sm text-blue-800">
            <p className="font-medium mb-1">Format Export:</p>
            <ul className="space-y-1 text-xs">
              <li>• <strong>TXT:</strong> Laporan lengkap dalam format teks</li>
              <li>• <strong>CSV:</strong> Data tabular untuk analisis lebih lanjut</li>
              <li>• <strong>Salin:</strong> Copy teks ke clipboard untuk paste di aplikasi lain</li>
              <li>• <strong>Bagikan:</strong> Share link hasil analisis</li>
            </ul>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}