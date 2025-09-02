'use client'

import { useState, useEffect } from 'react'
import { Card } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { useAuthStore } from '@/stores/auth-store'
import { useAuth } from '@/hooks/use-auth'
import { useRouter } from 'next/navigation'

interface QuotaInfo {
  current_usage: number
  quota_limit: number
  quota_remaining: number
  reset_date: string
  subscription_tier: string
}

interface SubscriptionFeatures {
  [key: string]: {
    name: string
    color: string
    features: string[]
    quota: number
    price: string
  }
}

const subscriptionTiers: SubscriptionFeatures = {
  free: {
    name: 'Free',
    color: 'bg-gray-100 text-gray-800',
    features: [
      '5 location analyses per month',
      'Basic heatmap access',
      'Single location scoring',
      'Community support'
    ],
    quota: 5,
    price: 'Free'
  },
  pro: {
    name: 'Pro',
    color: 'bg-blue-100 text-blue-800',
    features: [
      '100 location analyses per month',
      'Full heatmap access',
      'Location comparison (up to 3)',
      'Business recommendations',
      'Email support'
    ],
    quota: 100,
    price: 'Rp 99,000/month'
  },
  business: {
    name: 'Business',
    color: 'bg-green-100 text-green-800',
    features: [
      '500 location analyses per month',
      'Multi-branch optimization',
      'Custom reports',
      'Priority support',
      'API access'
    ],
    quota: 500,
    price: 'Rp 299,000/month'
  },
  enterprise: {
    name: 'Enterprise',
    color: 'bg-purple-100 text-purple-800',
    features: [
      'Unlimited location analyses',
      'White-label solution',
      'Custom integrations',
      'Dedicated support',
      'Advanced analytics'
    ],
    quota: -1, // Unlimited
    price: 'Custom pricing'
  }
}

interface SubscriptionStatusProps {
  showUpgradeOptions?: boolean
  compact?: boolean
}

export function SubscriptionStatus({ showUpgradeOptions = false, compact = false }: SubscriptionStatusProps) {
  const { user, token } = useAuthStore()
  const { makeAuthenticatedRequest } = useAuth()
  const router = useRouter()
  const [quotaInfo, setQuotaInfo] = useState<QuotaInfo | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    const loadQuotaInfo = async () => {
      if (!token) return

      try {
        const response = await makeAuthenticatedRequest('/api/auth/quota')
        if (response.ok) {
          const data = await response.json()
          setQuotaInfo(data)
        }
      } catch (error) {
        console.error('Failed to load quota info:', error)
      } finally {
        setIsLoading(false)
      }
    }

    loadQuotaInfo()
  }, [token, makeAuthenticatedRequest])

  if (!user || isLoading) {
    return (
      <Card className="p-4">
        <div className="animate-pulse">
          <div className="h-4 bg-gray-200 rounded w-1/2 mb-2"></div>
          <div className="h-3 bg-gray-200 rounded w-3/4"></div>
        </div>
      </Card>
    )
  }

  const currentTier = subscriptionTiers[user.subscription_tier] || subscriptionTiers.free
  const quotaPercentage = quotaInfo ? 
    (quotaInfo.quota_limit > 0 ? (quotaInfo.current_usage / quotaInfo.quota_limit) * 100 : 0) : 0

  if (compact) {
    return (
      <div className="flex items-center gap-3">
        <Badge className={currentTier.color}>
          {currentTier.name}
        </Badge>
        {quotaInfo && quotaInfo.quota_limit > 0 && (
          <div className="flex items-center gap-2 text-sm">
            <span className="text-gray-600">
              {quotaInfo.current_usage}/{quotaInfo.quota_limit}
            </span>
            <div className="w-16 bg-gray-200 rounded-full h-2">
              <div 
                className={`h-2 rounded-full ${
                  quotaPercentage > 90 ? 'bg-red-500' : 
                  quotaPercentage > 70 ? 'bg-yellow-500' : 'bg-green-500'
                }`}
                style={{ width: `${Math.min(quotaPercentage, 100)}%` }}
              />
            </div>
          </div>
        )}
      </div>
    )
  }

  return (
    <div className="space-y-4">
      {/* Current Subscription */}
      <Card className="p-6">
        <div className="flex items-start justify-between mb-4">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <h3 className="text-lg font-semibold">Current Plan</h3>
              <Badge className={currentTier.color}>
                {currentTier.name}
              </Badge>
            </div>
            <p className="text-gray-600">{currentTier.price}</p>
          </div>
          {showUpgradeOptions && user.subscription_tier !== 'enterprise' && (
            <Button 
              onClick={() => router.push('/upgrade')}
              variant="outline"
            >
              Upgrade Plan
            </Button>
          )}
        </div>

        {/* Usage Information */}
        {quotaInfo && (
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-sm font-medium text-gray-700">API Usage This Month</span>
              <span className="text-sm text-gray-600">
                {quotaInfo.quota_limit > 0 ? (
                  `${quotaInfo.current_usage} / ${quotaInfo.quota_limit}`
                ) : (
                  `${quotaInfo.current_usage} (Unlimited)`
                )}
              </span>
            </div>
            
            {quotaInfo.quota_limit > 0 && (
              <div className="w-full bg-gray-200 rounded-full h-3">
                <div 
                  className={`h-3 rounded-full transition-all duration-300 ${
                    quotaPercentage > 90 ? 'bg-red-500' : 
                    quotaPercentage > 70 ? 'bg-yellow-500' : 'bg-green-500'
                  }`}
                  style={{ width: `${Math.min(quotaPercentage, 100)}%` }}
                />
              </div>
            )}
            
            <div className="flex justify-between text-xs text-gray-500">
              <span>
                {quotaInfo.quota_remaining > 0 ? (
                  `${quotaInfo.quota_remaining} remaining`
                ) : quotaInfo.quota_limit > 0 ? (
                  'Quota exceeded'
                ) : (
                  'Unlimited usage'
                )}
              </span>
              <span>
                Resets {new Date(quotaInfo.reset_date).toLocaleDateString()}
              </span>
            </div>

            {quotaPercentage > 90 && quotaInfo.quota_limit > 0 && (
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3">
                <p className="text-sm text-yellow-800">
                  ⚠️ You&apos;re approaching your monthly quota limit. 
                  {user.subscription_tier === 'free' && (
                    <span className="ml-1">
                      <button 
                        onClick={() => router.push('/upgrade')}
                        className="text-yellow-900 underline hover:no-underline"
                      >
                        Upgrade your plan
                      </button> for more analyses.
                    </span>
                  )}
                </p>
              </div>
            )}
          </div>
        )}

        {/* Current Plan Features */}
        <div className="mt-4">
          <h4 className="text-sm font-medium text-gray-700 mb-2">Plan Features</h4>
          <ul className="text-sm text-gray-600 space-y-1">
            {currentTier.features.map((feature, index) => (
              <li key={index} className="flex items-center gap-2">
                <span className="text-green-500">✓</span>
                {feature}
              </li>
            ))}
          </ul>
        </div>
      </Card>

      {/* Upgrade Options */}
      {showUpgradeOptions && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {Object.entries(subscriptionTiers).map(([tier, details]) => {
            const isCurrentTier = user.subscription_tier === tier
            const isUpgrade = Object.keys(subscriptionTiers).indexOf(tier) > 
                            Object.keys(subscriptionTiers).indexOf(user.subscription_tier)

            return (
              <Card 
                key={tier} 
                className={`p-4 ${isCurrentTier ? 'ring-2 ring-blue-500' : ''}`}
              >
                <div className="text-center">
                  <Badge className={details.color}>
                    {details.name}
                  </Badge>
                  <p className="text-lg font-semibold mt-2">{details.price}</p>
                  
                  <ul className="text-xs text-gray-600 mt-3 space-y-1 text-left">
                    {details.features.slice(0, 3).map((feature, index) => (
                      <li key={index} className="flex items-start gap-1">
                        <span className="text-green-500 mt-0.5">✓</span>
                        <span>{feature}</span>
                      </li>
                    ))}
                  </ul>

                  <Button
                    className="w-full mt-4"
                    variant={isCurrentTier ? "outline" : "default"}
                    disabled={isCurrentTier}
                    onClick={() => {
                      if (isUpgrade) {
                        router.push(`/upgrade?plan=${tier}`)
                      }
                    }}
                  >
                    {isCurrentTier ? 'Current Plan' : isUpgrade ? 'Upgrade' : 'Downgrade'}
                  </Button>
                </div>
              </Card>
            )
          })}
        </div>
      )}
    </div>
  )
}