'use client'

import React from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Building2 } from 'lucide-react'

export default function TestMultiBranchPage() {
  return (
    <div className="container mx-auto px-4 py-6 space-y-6">
      {/* Header */}
      <div className="text-center space-y-2">
        <h1 className="text-3xl font-bold flex items-center justify-center gap-2">
          <Building2 className="h-8 w-8" />
          Test Multi-Branch Page
        </h1>
        <p className="text-gray-600 max-w-2xl mx-auto">
          This is a test page to check if basic styling works correctly.
        </p>
      </div>

      {/* Test Card */}
      <Card className="max-w-md mx-auto">
        <CardHeader>
          <CardTitle>Test Card</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-gray-700 mb-4">
            If you can see this card with proper styling, then CSS is working correctly.
          </p>
          <Button className="w-full">
            Test Button
          </Button>
        </CardContent>
      </Card>

      {/* Test Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 max-w-4xl mx-auto">
        <div className="bg-blue-50 p-4 rounded-lg text-center">
          <div className="text-2xl font-bold text-blue-600">Test 1</div>
          <div className="text-sm text-blue-800">Blue Card</div>
        </div>
        <div className="bg-green-50 p-4 rounded-lg text-center">
          <div className="text-2xl font-bold text-green-600">Test 2</div>
          <div className="text-sm text-green-800">Green Card</div>
        </div>
        <div className="bg-purple-50 p-4 rounded-lg text-center">
          <div className="text-2xl font-bold text-purple-600">Test 3</div>
          <div className="text-sm text-purple-800">Purple Card</div>
        </div>
      </div>
    </div>
  )
}