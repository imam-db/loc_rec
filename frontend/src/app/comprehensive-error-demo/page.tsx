"use client"

import React from 'react'
import Link from 'next/link'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { ErrorHandlingIntegration } from '@/components/error/error-handling-integration'
import { 
  MapPin, 
  BarChart3, 
  Users, 
  Zap, 
  Shield, 
  CheckCircle, 
  AlertTriangle,
  Wifi,
  RefreshCw,
  ArrowLeft
} from 'lucide-react'

export default function ComprehensiveErrorDemoPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <Link href="/">
                <Button variant="ghost" size="sm">
                  <ArrowLeft className="w-4 h-4 mr-2" />
                  Back to Home
                </Button>
              </Link>
              <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
                <Shield className="w-5 h-5 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">Error Handling Demo</h1>
                <p className="text-sm text-gray-600">Comprehensive Error Management System</p>
              </div>
            </div>
            
            <nav className="flex items-center space-x-4">
              <Link href="/analysis">
                <Button variant="outline" size="sm">
                  <BarChart3 className="w-4 h-4 mr-2" />
                  Analysis
                </Button>
              </Link>
              <Link href="/heatmap">
                <Button variant="outline" size="sm">
                  <Zap className="w-4 h-4 mr-2" />
                  Heatmap
                </Button>
              </Link>
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-6 py-8">
        {/* Hero Section */}
        <div className="text-center mb-12">
          <h2 className="text-4xl font-bold text-gray-900 mb-4">
            Comprehensive Error Handling & User Feedback
          </h2>
          <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
            Demonstrating robust error handling, retry logic, loading states, and user feedback systems 
            for a production-ready location intelligence application.
          </p>
          
          <div className="flex flex-wrap justify-center gap-3 mb-8">
            <Badge variant="default" className="px-3 py-1">
              <CheckCircle className="w-3 h-3 mr-1" />
              Error Boundaries
            </Badge>
            <Badge variant="default" className="px-3 py-1">
              <RefreshCw className="w-3 h-3 mr-1" />
              Retry Logic
            </Badge>
            <Badge variant="default" className="px-3 py-1">
              <Wifi className="w-3 h-3 mr-1" />
              Network Awareness
            </Badge>
            <Badge variant="default" className="px-3 py-1">
              <AlertTriangle className="w-3 h-3 mr-1" />
              User Feedback
            </Badge>
          </div>
        </div>

        {/* Feature Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
          <Card className="border-green-200 bg-green-50">
            <CardHeader className="pb-3">
              <CardTitle className="text-lg flex items-center text-green-800">
                <CheckCircle className="w-5 h-5 mr-2" />
                Error Boundaries
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-green-700">
                Global and component-level error boundaries with graceful fallbacks and recovery options.
              </p>
            </CardContent>
          </Card>

          <Card className="border-blue-200 bg-blue-50">
            <CardHeader className="pb-3">
              <CardTitle className="text-lg flex items-center text-blue-800">
                <RefreshCw className="w-5 h-5 mr-2" />
                Retry Logic
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-blue-700">
                Intelligent retry mechanisms with exponential backoff for failed API calls and operations.
              </p>
            </CardContent>
          </Card>

          <Card className="border-purple-200 bg-purple-50">
            <CardHeader className="pb-3">
              <CardTitle className="text-lg flex items-center text-purple-800">
                <Wifi className="w-5 h-5 mr-2" />
                Network Awareness
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-purple-700">
                Real-time network status monitoring with offline detection and appropriate user messaging.
              </p>
            </CardContent>
          </Card>

          <Card className="border-orange-200 bg-orange-50">
            <CardHeader className="pb-3">
              <CardTitle className="text-lg flex items-center text-orange-800">
                <AlertTriangle className="w-5 h-5 mr-2" />
                User Feedback
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-orange-700">
                Comprehensive notification system with success, error, warning, and info messages.
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Interactive Demo */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle className="text-2xl flex items-center">
              <Shield className="w-6 h-6 mr-3" />
              Interactive Error Handling Demo
            </CardTitle>
            <p className="text-gray-600">
              Try the components below to see error handling, retry logic, and user feedback in action.
            </p>
          </CardHeader>
          <CardContent>
            <ErrorHandlingIntegration />
          </CardContent>
        </Card>

        {/* Implementation Details */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <BarChart3 className="w-5 h-5 mr-2" />
                Implementation Features
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-start space-x-3">
                <CheckCircle className="w-4 h-4 text-green-600 mt-0.5 flex-shrink-0" />
                <div>
                  <div className="font-medium text-sm">Global Error Boundary</div>
                  <div className="text-xs text-gray-600">Catches unhandled errors with user-friendly fallbacks</div>
                </div>
              </div>
              
              <div className="flex items-start space-x-3">
                <CheckCircle className="w-4 h-4 text-green-600 mt-0.5 flex-shrink-0" />
                <div>
                  <div className="font-medium text-sm">API Error Handling</div>
                  <div className="text-xs text-gray-600">Automatic retry with exponential backoff and user feedback</div>
                </div>
              </div>
              
              <div className="flex items-start space-x-3">
                <CheckCircle className="w-4 h-4 text-green-600 mt-0.5 flex-shrink-0" />
                <div>
                  <div className="font-medium text-sm">Loading States</div>
                  <div className="text-xs text-gray-600">Comprehensive loading indicators for all async operations</div>
                </div>
              </div>
              
              <div className="flex items-start space-x-3">
                <CheckCircle className="w-4 h-4 text-green-600 mt-0.5 flex-shrink-0" />
                <div>
                  <div className="font-medium text-sm">Offline Detection</div>
                  <div className="text-xs text-gray-600">Network status monitoring with appropriate messaging</div>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Users className="w-5 h-5 mr-2" />
                User Experience Benefits
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-start space-x-3">
                <CheckCircle className="w-4 h-4 text-blue-600 mt-0.5 flex-shrink-0" />
                <div>
                  <div className="font-medium text-sm">Clear Error Messages</div>
                  <div className="text-xs text-gray-600">User-friendly error descriptions in Indonesian</div>
                </div>
              </div>
              
              <div className="flex items-start space-x-3">
                <CheckCircle className="w-4 h-4 text-blue-600 mt-0.5 flex-shrink-0" />
                <div>
                  <div className="font-medium text-sm">Recovery Options</div>
                  <div className="text-xs text-gray-600">Always provide ways for users to recover from errors</div>
                </div>
              </div>
              
              <div className="flex items-start space-x-3">
                <CheckCircle className="w-4 h-4 text-blue-600 mt-0.5 flex-shrink-0" />
                <div>
                  <div className="font-medium text-sm">Progress Feedback</div>
                  <div className="text-xs text-gray-600">Real-time feedback for long-running operations</div>
                </div>
              </div>
              
              <div className="flex items-start space-x-3">
                <CheckCircle className="w-4 h-4 text-blue-600 mt-0.5 flex-shrink-0" />
                <div>
                  <div className="font-medium text-sm">Graceful Degradation</div>
                  <div className="text-xs text-gray-600">App remains functional even when some features fail</div>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Quick Links */}
        <Card>
          <CardHeader>
            <CardTitle>Explore More Features</CardTitle>
            <p className="text-gray-600">
              Check out other parts of the Location Intelligence application
            </p>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <Link href="/analysis">
                <Button variant="outline" className="w-full h-auto p-4 flex flex-col items-center space-y-2">
                  <BarChart3 className="w-8 h-8 text-blue-600" />
                  <div className="text-center">
                    <div className="font-medium">Location Analysis</div>
                    <div className="text-xs text-gray-600">Analyze business potential</div>
                  </div>
                </Button>
              </Link>
              
              <Link href="/heatmap">
                <Button variant="outline" className="w-full h-auto p-4 flex flex-col items-center space-y-2">
                  <Zap className="w-8 h-8 text-orange-600" />
                  <div className="text-center">
                    <div className="font-medium">Heatmap View</div>
                    <div className="text-xs text-gray-600">Visualize area potential</div>
                  </div>
                </Button>
              </Link>
              
              <Link href="/multi-branch">
                <Button variant="outline" className="w-full h-auto p-4 flex flex-col items-center space-y-2">
                  <Users className="w-8 h-8 text-green-600" />
                  <div className="text-center">
                    <div className="font-medium">Multi-Branch Planning</div>
                    <div className="text-xs text-gray-600">Optimize branch locations</div>
                  </div>
                </Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      </main>

      {/* Footer */}
      <footer className="bg-white border-t mt-12">
        <div className="container mx-auto px-6 py-8">
          <div className="text-center text-gray-600">
            <p className="mb-2">Location Intelligence App - Comprehensive Error Handling Demo</p>
            <p className="text-sm">Built with Next.js, TypeScript, and robust error handling patterns</p>
          </div>
        </div>
      </footer>
    </div>
  )
}