'use client'

import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card } from '@/components/ui/card'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Badge } from '@/components/ui/badge'
import { useAuthStore } from '@/stores/auth-store'
import { useToast } from '@/hooks/use-toast'

interface UserProfileData {
  full_name: string
  phone?: string
  company?: string
  business_type?: string
}

interface PasswordChangeData {
  current_password: string
  new_password: string
  confirm_password: string
}

interface QuotaInfo {
  current_usage: number
  quota_limit: number
  quota_remaining: number
  reset_date: string
  subscription_tier: string
}

const businessTypes = [
  { value: 'restaurant', label: 'Restaurant & Food Service' },
  { value: 'retail', label: 'Retail & Shopping' },
  { value: 'service', label: 'Service Business' },
  { value: 'franchise', label: 'Franchise' },
  { value: 'investment', label: 'Investment & Development' },
  { value: 'other', label: 'Other' }
]

const subscriptionTiers = {
  free: { name: 'Free', color: 'bg-gray-100 text-gray-800' },
  pro: { name: 'Pro', color: 'bg-blue-100 text-blue-800' },
  business: { name: 'Business', color: 'bg-green-100 text-green-800' },
  enterprise: { name: 'Enterprise', color: 'bg-purple-100 text-purple-800' }
}

export function UserProfile() {
  const { user, token, setUser } = useAuthStore()
  const { toast } = useToast()
  
  const [profileData, setProfileData] = useState<UserProfileData>({
    full_name: '',
    phone: '',
    company: '',
    business_type: ''
  })
  
  const [passwordData, setPasswordData] = useState<PasswordChangeData>({
    current_password: '',
    new_password: '',
    confirm_password: ''
  })
  
  const [quotaInfo, setQuotaInfo] = useState<QuotaInfo | null>(null)
  const [isLoadingProfile, setIsLoadingProfile] = useState(false)
  const [isLoadingPassword, setIsLoadingPassword] = useState(false)
  const [isLoadingQuota, setIsLoadingQuota] = useState(true)
  const [profileErrors, setProfileErrors] = useState<Partial<UserProfileData>>({})
  const [passwordErrors, setPasswordErrors] = useState<Partial<PasswordChangeData>>({})

  // Load user profile data
  useEffect(() => {
    if (user) {
      setProfileData({
        full_name: user.full_name || '',
        phone: user.phone || '',
        company: user.company || '',
        business_type: user.business_type || ''
      })
    }
  }, [user])

  // Load quota information
  useEffect(() => {
    const loadQuotaInfo = async () => {
      if (!token) return

      try {
        const response = await fetch('/api/auth/quota', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        })

        if (response.ok) {
          const data = await response.json()
          setQuotaInfo(data)
        }
      } catch (error) {
        console.error('Failed to load quota info:', error)
      } finally {
        setIsLoadingQuota(false)
      }
    }

    loadQuotaInfo()
  }, [token])

  const validateProfileForm = (): boolean => {
    const newErrors: Partial<UserProfileData> = {}

    if (!profileData.full_name) {
      newErrors.full_name = 'Full name is required'
    } else if (profileData.full_name.length < 2) {
      newErrors.full_name = 'Full name must be at least 2 characters'
    }

    if (profileData.phone && !/^[\+]?[1-9][\d]{0,15}$/.test(profileData.phone.replace(/\s/g, ''))) {
      newErrors.phone = 'Please enter a valid phone number'
    }

    setProfileErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const validatePasswordForm = (): boolean => {
    const newErrors: Partial<PasswordChangeData> = {}

    if (!passwordData.current_password) {
      newErrors.current_password = 'Current password is required'
    }

    if (!passwordData.new_password) {
      newErrors.new_password = 'New password is required'
    } else if (passwordData.new_password.length < 8) {
      newErrors.new_password = 'Password must be at least 8 characters'
    } else if (!/(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/.test(passwordData.new_password)) {
      newErrors.new_password = 'Password must contain uppercase, lowercase, and number'
    }

    if (!passwordData.confirm_password) {
      newErrors.confirm_password = 'Please confirm your new password'
    } else if (passwordData.new_password !== passwordData.confirm_password) {
      newErrors.confirm_password = 'Passwords do not match'
    }

    setPasswordErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleProfileSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!validateProfileForm() || !token) {
      return
    }

    setIsLoadingProfile(true)
    setProfileErrors({})

    try {
      const response = await fetch('/api/users/profile', {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(profileData),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Failed to update profile')
      }

      // Update user in store
      setUser({ ...user!, ...data })

      toast({
        title: 'Profile updated',
        description: 'Your profile has been successfully updated.',
      })
    } catch (error) {
      console.error('Profile update error:', error)
      toast({
        title: 'Update failed',
        description: error instanceof Error ? error.message : 'Please try again',
        variant: 'destructive',
      })
    } finally {
      setIsLoadingProfile(false)
    }
  }

  const handlePasswordSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!validatePasswordForm() || !token) {
      return
    }

    setIsLoadingPassword(true)
    setPasswordErrors({})

    try {
      const response = await fetch('/api/users/password', {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          current_password: passwordData.current_password,
          new_password: passwordData.new_password
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        if (response.status === 400 && data.detail === 'Current password is incorrect') {
          setPasswordErrors({ current_password: 'Current password is incorrect' })
          return
        }
        throw new Error(data.detail || 'Failed to update password')
      }

      // Clear form
      setPasswordData({
        current_password: '',
        new_password: '',
        confirm_password: ''
      })

      toast({
        title: 'Password updated',
        description: 'Your password has been successfully changed.',
      })
    } catch (error) {
      console.error('Password update error:', error)
      toast({
        title: 'Update failed',
        description: error instanceof Error ? error.message : 'Please try again',
        variant: 'destructive',
      })
    } finally {
      setIsLoadingPassword(false)
    }
  }

  const handleProfileInputChange = (field: keyof UserProfileData) => (
    e: React.ChangeEvent<HTMLInputElement>
  ) => {
    setProfileData(prev => ({
      ...prev,
      [field]: e.target.value
    }))
    
    if (profileErrors[field]) {
      setProfileErrors(prev => ({
        ...prev,
        [field]: undefined
      }))
    }
  }

  const handlePasswordInputChange = (field: keyof PasswordChangeData) => (
    e: React.ChangeEvent<HTMLInputElement>
  ) => {
    setPasswordData(prev => ({
      ...prev,
      [field]: e.target.value
    }))
    
    if (passwordErrors[field]) {
      setPasswordErrors(prev => ({
        ...prev,
        [field]: undefined
      }))
    }
  }

  const handleSelectChange = (field: keyof UserProfileData) => (value: string) => {
    setProfileData(prev => ({
      ...prev,
      [field]: value
    }))
    
    if (profileErrors[field]) {
      setProfileErrors(prev => ({
        ...prev,
        [field]: undefined
      }))
    }
  }

  if (!user) {
    return (
      <div className="text-center py-8">
        <p className="text-gray-600">Please log in to view your profile.</p>
      </div>
    )
  }

  const quotaPercentage = quotaInfo ? (quotaInfo.current_usage / quotaInfo.quota_limit) * 100 : 0

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Subscription & Quota Info */}
      <Card className="p-6">
        <h3 className="text-lg font-semibold mb-4">Subscription & Usage</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span className="text-sm font-medium text-gray-700">Current Plan:</span>
              <Badge className={subscriptionTiers[user.subscription_tier as keyof typeof subscriptionTiers]?.color}>
                {subscriptionTiers[user.subscription_tier as keyof typeof subscriptionTiers]?.name || user.subscription_tier}
              </Badge>
            </div>
            <p className="text-sm text-gray-600">
              Email: {user.email}
            </p>
          </div>
          
          {!isLoadingQuota && quotaInfo && (
            <div>
              <div className="flex justify-between items-center mb-2">
                <span className="text-sm font-medium text-gray-700">API Usage</span>
                <span className="text-sm text-gray-600">
                  {quotaInfo.current_usage} / {quotaInfo.quota_limit}
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className={`h-2 rounded-full ${
                    quotaPercentage > 90 ? 'bg-red-500' : 
                    quotaPercentage > 70 ? 'bg-yellow-500' : 'bg-green-500'
                  }`}
                  style={{ width: `${Math.min(quotaPercentage, 100)}%` }}
                />
              </div>
              <p className="text-xs text-gray-500 mt-1">
                Resets on {new Date(quotaInfo.reset_date).toLocaleDateString()}
              </p>
            </div>
          )}
        </div>
      </Card>

      {/* Profile Information */}
      <Card className="p-6">
        <h3 className="text-lg font-semibold mb-4">Profile Information</h3>
        <form onSubmit={handleProfileSubmit} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label htmlFor="full_name" className="block text-sm font-medium text-gray-700 mb-1">
                Full Name *
              </label>
              <Input
                id="full_name"
                type="text"
                value={profileData.full_name}
                onChange={handleProfileInputChange('full_name')}
                className={profileErrors.full_name ? 'border-red-500' : ''}
                disabled={isLoadingProfile}
              />
              {profileErrors.full_name && (
                <p className="text-red-500 text-sm mt-1">{profileErrors.full_name}</p>
              )}
            </div>

            <div>
              <label htmlFor="phone" className="block text-sm font-medium text-gray-700 mb-1">
                Phone Number
              </label>
              <Input
                id="phone"
                type="tel"
                value={profileData.phone}
                onChange={handleProfileInputChange('phone')}
                className={profileErrors.phone ? 'border-red-500' : ''}
                disabled={isLoadingProfile}
              />
              {profileErrors.phone && (
                <p className="text-red-500 text-sm mt-1">{profileErrors.phone}</p>
              )}
            </div>

            <div>
              <label htmlFor="company" className="block text-sm font-medium text-gray-700 mb-1">
                Company/Organization
              </label>
              <Input
                id="company"
                type="text"
                value={profileData.company}
                onChange={handleProfileInputChange('company')}
                disabled={isLoadingProfile}
              />
            </div>

            <div>
              <label htmlFor="business_type" className="block text-sm font-medium text-gray-700 mb-1">
                Business Type
              </label>
              <Select
                value={profileData.business_type}
                onValueChange={handleSelectChange('business_type')}
                disabled={isLoadingProfile}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Select business type" />
                </SelectTrigger>
                <SelectContent>
                  {businessTypes.map((type) => (
                    <SelectItem key={type.value} value={type.value}>
                      {type.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>

          <Button
            type="submit"
            disabled={isLoadingProfile}
          >
            {isLoadingProfile ? 'Updating...' : 'Update Profile'}
          </Button>
        </form>
      </Card>

      {/* Change Password */}
      <Card className="p-6">
        <h3 className="text-lg font-semibold mb-4">Change Password</h3>
        <form onSubmit={handlePasswordSubmit} className="space-y-4">
          <div>
            <label htmlFor="current_password" className="block text-sm font-medium text-gray-700 mb-1">
              Current Password *
            </label>
            <Input
              id="current_password"
              type="password"
              value={passwordData.current_password}
              onChange={handlePasswordInputChange('current_password')}
              className={passwordErrors.current_password ? 'border-red-500' : ''}
              disabled={isLoadingPassword}
            />
            {passwordErrors.current_password && (
              <p className="text-red-500 text-sm mt-1">{passwordErrors.current_password}</p>
            )}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label htmlFor="new_password" className="block text-sm font-medium text-gray-700 mb-1">
                New Password *
              </label>
              <Input
                id="new_password"
                type="password"
                value={passwordData.new_password}
                onChange={handlePasswordInputChange('new_password')}
                className={passwordErrors.new_password ? 'border-red-500' : ''}
                disabled={isLoadingPassword}
              />
              {passwordErrors.new_password && (
                <p className="text-red-500 text-sm mt-1">{passwordErrors.new_password}</p>
              )}
            </div>

            <div>
              <label htmlFor="confirm_password" className="block text-sm font-medium text-gray-700 mb-1">
                Confirm New Password *
              </label>
              <Input
                id="confirm_password"
                type="password"
                value={passwordData.confirm_password}
                onChange={handlePasswordInputChange('confirm_password')}
                className={passwordErrors.confirm_password ? 'border-red-500' : ''}
                disabled={isLoadingPassword}
              />
              {passwordErrors.confirm_password && (
                <p className="text-red-500 text-sm mt-1">{passwordErrors.confirm_password}</p>
              )}
            </div>
          </div>

          <Button
            type="submit"
            disabled={isLoadingPassword}
          >
            {isLoadingPassword ? 'Updating...' : 'Change Password'}
          </Button>
        </form>
      </Card>
    </div>
  )
}