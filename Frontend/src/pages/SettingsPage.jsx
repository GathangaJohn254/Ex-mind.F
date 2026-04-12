import React, { useState } from 'react'
import { useQuery } from 'react-query'
import { userService } from '../services/user'
import { Settings, User, Shield, Database, CreditCard, Bell, Palette } from 'lucide-react'
import AccountSettings from '../components/settings/AccountSettings'
import SecuritySettings from '../components/settings/SecuritySettings'
import DataSettings from '../components/settings/DataSettings'
import SubscriptionSettings from '../components/settings/SubscriptionSettings'
import NotificationPreferences from '../components/preferences/NotificationPreferences'
import ThemePreferences from '../components/preferences/ThemePreferences'
import LoadingSpinner from '../components/common/LoadingSpinner'

const SettingsPage = () => {
  const [activeTab, setActiveTab] = useState('account')
  
  const { data: profile, isLoading, refetch } = useQuery(
    'userProfile',
    () => userService.getProfile(),
    { staleTime: 5 * 60 * 1000 }
  )

  const { data: preferences, isLoading: prefsLoading } = useQuery(
    'userPreferences',
    () => userService.getPreferences(),
    { staleTime: 5 * 60 * 1000 }
  )

  const tabs = [
    { id: 'account', label: 'Account', icon: User },
    { id: 'security', label: 'Security', icon: Shield },
    { id: 'notifications', label: 'Notifications', icon: Bell },
    { id: 'appearance', label: 'Appearance', icon: Palette },
    { id: 'data', label: 'Data', icon: Database },
    { id: 'subscription', label: 'Subscription', icon: CreditCard },
  ]

  if (isLoading || prefsLoading) {
    return (
      <div className="flex justify-center py-12">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
        <p className="text-gray-600 mt-1">Manage your account preferences</p>
      </div>

      <div className="flex space-x-2 border-b border-gray-200 overflow-x-auto">
        {tabs.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center px-4 py-2 text-sm font-medium whitespace-nowrap transition-colors ${
              activeTab === tab.id
                ? 'text-primary-600 border-b-2 border-primary-600'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            <tab.icon className="h-4 w-4 mr-2" />
            {tab.label}
          </button>
        ))}
      </div>

      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        {activeTab === 'account' && <AccountSettings profile={profile} onUpdate={refetch} />}
        {activeTab === 'security' && <SecuritySettings />}
        {activeTab === 'notifications' && <NotificationPreferences preferences={preferences} onUpdate={refetch} />}
        {activeTab === 'appearance' && <ThemePreferences preferences={preferences} onUpdate={refetch} />}
        {activeTab === 'data' && <DataSettings />}
        {activeTab === 'subscription' && <SubscriptionSettings />}
      </div>
    </div>
  )
}

export default SettingsPage