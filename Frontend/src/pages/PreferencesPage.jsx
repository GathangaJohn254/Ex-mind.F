import React, { useState } from 'react'
import { useQuery } from 'react-query'
import { preferencesService } from '../services/preferences'
import { Globe, Bell, Palette, Shield, Save, RefreshCw } from 'lucide-react'
import LanguagePreferences from '../components/preferences/LanguagePreferences'
import NotificationPreferences from '../components/preferences/NotificationPreferences'
import ThemePreferences from '../components/preferences/ThemePreferences'
import PrivacyPreferences from '../components/preferences/PrivacyPreferences'
import LoadingSpinner from '../components/common/LoadingSpinner'

const PreferencesPage = () => {
  const [activeTab, setActiveTab] = useState('language')
  const { data: preferences, isLoading, refetch } = useQuery(
    'userPreferences',
    () => preferencesService.getPreferences(),
    { staleTime: 5 * 60 * 1000 }
  )

  const tabs = [
    { id: 'language', label: 'Language', icon: Globe },
    { id: 'appearance', label: 'Appearance', icon: Palette },
    { id: 'notifications', label: 'Notifications', icon: Bell },
    { id: 'privacy', label: 'Privacy', icon: Shield },
  ]

  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Preferences</h1>
          <p className="text-gray-600 mt-1">Customize your experience</p>
        </div>
        <button
          onClick={() => refetch()}
          className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100"
          title="Refresh"
        >
          <RefreshCw className="h-5 w-5" />
        </button>
      </div>

      <div className="flex space-x-2 border-b border-gray-200">
        {tabs.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center px-4 py-2 text-sm font-medium transition-colors ${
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
        {activeTab === 'language' && <LanguagePreferences preferences={preferences} onUpdate={refetch} />}
        {activeTab === 'appearance' && <ThemePreferences preferences={preferences} onUpdate={refetch} />}
        {activeTab === 'notifications' && <NotificationPreferences preferences={preferences} onUpdate={refetch} />}
        {activeTab === 'privacy' && <PrivacyPreferences preferences={preferences} onUpdate={refetch} />}
      </div>
    </div>
  )
}

export default PreferencesPage