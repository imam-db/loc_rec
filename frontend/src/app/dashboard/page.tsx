'use client'

import { ProtectedRoute } from '@/components/features/auth/protected-route'
import { SubscriptionStatus } from '@/components/features/auth/subscription-status'
import { Card } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { useAuthStore } from '@/stores/auth-store'
import { useRouter } from 'next/navigation'

function DashboardContent() {
  const { user } = useAuthStore()
  const router = useRouter()

  const quickActions = [
    {
      title: 'Analyze Location',
      description: 'Get a business prospect score for any location',
      href: '/analysis',
      icon: '📍'
    },
    {
      title: 'View Heatmap',
      description: 'Explore business opportunities across Surabaya',
      href: '/heatmap',
      icon: '🗺️'
    },
    {
      title: 'Compare Locations',
      description: 'Compare multiple locations side by side',
      href: '/comparison',
      icon: '⚖️'
    },
    {
      title: 'Multi-Branch Planning',
      description: 'Plan optimal distribution for multiple branches',
      href: '/multi-branch',
      icon: '🏢'
    },
    {
      title: 'Business Recommendations',
      description: 'Get business suggestions based on your budget',
      href: '/business-recommendation',
      icon: '💡'
    }
  ]

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">
                Welcome back, {user?.full_name || user?.email}!
              </h1>
              <p className="text-gray-600 mt-1">
                Ready to find the perfect business location?
              </p>
            </div>
            <div className="flex items-center gap-4">
              <Button
                variant="outline"
                onClick={() => router.push('/profile')}
              >
                Profile Settings
              </Button>
              <Button
                onClick={() => router.push('/analysis')}
              >
                Start Analysis
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Quick Actions */}
            <Card className="p-6">
              <h2 className="text-lg font-semibold mb-4">Quick Actions</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {quickActions.map((action) => (
                  <button
                    key={action.href}
                    onClick={() => router.push(action.href)}
                    className="text-left p-4 border border-gray-200 rounded-lg hover:border-blue-300 hover:bg-blue-50 transition-colors"
                  >
                    <div className="flex items-start gap-3">
                      <span className="text-2xl">{action.icon}</span>
                      <div>
                        <h3 className="font-medium text-gray-900">{action.title}</h3>
                        <p className="text-sm text-gray-600 mt-1">{action.description}</p>
                      </div>
                    </div>
                  </button>
                ))}
              </div>
            </Card>

            {/* Recent Activity */}
            <Card className="p-6">
              <h2 className="text-lg font-semibold mb-4">Recent Activity</h2>
              <div className="text-center py-8 text-gray-500">
                <p>No recent activity yet.</p>
                <p className="text-sm mt-1">Start analyzing locations to see your activity here.</p>
              </div>
            </Card>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Subscription Status */}
            <SubscriptionStatus showUpgradeOptions={false} />

            {/* Getting Started */}
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-4">Getting Started</h3>
              <div className="space-y-3">
                <div className="flex items-start gap-3">
                  <div className="w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-sm font-medium">
                    1
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">Choose a location</p>
                    <p className="text-sm text-gray-600">Click on the map or search for an address</p>
                  </div>
                </div>
                <div className="flex items-start gap-3">
                  <div className="w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-sm font-medium">
                    2
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">Select business type</p>
                    <p className="text-sm text-gray-600">Choose from restaurant, retail, service, and more</p>
                  </div>
                </div>
                <div className="flex items-start gap-3">
                  <div className="w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-sm font-medium">
                    3
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">Get insights</p>
                    <p className="text-sm text-gray-600">Receive detailed analysis and recommendations</p>
                  </div>
                </div>
              </div>
            </Card>

            {/* Support */}
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-4">Need Help?</h3>
              <div className="space-y-3">
                <Button variant="outline" className="w-full justify-start">
                  📚 View Documentation
                </Button>
                <Button variant="outline" className="w-full justify-start">
                  💬 Contact Support
                </Button>
                <Button variant="outline" className="w-full justify-start">
                  🎥 Watch Tutorials
                </Button>
              </div>
            </Card>
          </div>
        </div>
      </div>
    </div>
  )
}

export default function DashboardPage() {
  return (
    <ProtectedRoute>
      <DashboardContent />
    </ProtectedRoute>
  )
}