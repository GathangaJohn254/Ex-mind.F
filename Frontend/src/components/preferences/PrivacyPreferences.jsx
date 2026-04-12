import React, { useState } from 'react'
import { Shield, Eye, EyeOff, Users, Database, Trash2, Save } from 'lucide-react'
import Button from '../common/Button'
import { preferencesService } from '../../services/preferences'
import { toast } from 'react-hot-toast'

const PrivacyPreferences = ({ preferences, onUpdate }) => {
  const [settings, setSettings] = useState({
    share_anonymous_data: preferences?.privacy?.share_anonymous_data ?? true,
    allow_analytics: preferences?.privacy?.allow_analytics ?? true,
    allow_cookies: preferences?.privacy?.allow_cookies ?? true,
    profile_visibility: preferences?.privacy?.profile_visibility ?? 'private',
    show_last_seen: preferences?.privacy?.show_last_seen ?? false,
    show_activity_status: preferences?.privacy?.show_activity_status ?? false,
    show_mood_to_circle: preferences?.privacy?.show_mood_to_circle ?? false,
    data_retention_days: preferences?.privacy?.data_retention_days ?? 365,
  })
  const [isSaving, setIsSaving] = useState(false)

  const handleSave = async () => {
    setIsSaving(true)
    try {
      await preferencesService.updatePreferences({ privacy: settings })
      toast.success('Privacy preferences saved')
      onUpdate?.()
    } catch (error) {
      toast.error('Failed to save privacy preferences')
    } finally {
      setIsSaving(false)
    }
  }

  const visibilityOptions = [
    { value: 'public', label: 'Public', description: 'Anyone can see your profile' },
    { value: 'private', label: 'Private', description: 'Only you can see your profile' },
    { value: 'circle_only', label: 'Circle Only', description: 'Only your support circle can see your profile' },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-semibold text-gray-900 flex items-center">
          <Shield className="h-5 w-5 mr-2 text-primary-600" />
          Privacy & Data
        </h3>
        <p className="text-sm text-gray-500 mt-1">Control how your data is used and who can see your information</p>
      </div>

      {/* Data Sharing */}
      <div className="border border-gray-200 rounded-xl p-4">
        <div className="flex items-center space-x-2 mb-4">
          <Database className="h-5 w-5 text-gray-500" />
          <h4 className="font-medium text-gray-900">Data & Analytics</h4>
        </div>
        <div className="space-y-3">
          <label className="flex items-center justify-between cursor-pointer">
            <div>
              <span className="text-sm text-gray-700">Share anonymous usage data</span>
              <p className="text-xs text-gray-500">Help us improve by sharing anonymous usage statistics</p>
            </div>
            <button
              type="button"
              onClick={() => setSettings({ ...settings, share_anonymous_data: !settings.share_anonymous_data })}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.share_anonymous_data ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.share_anonymous_data ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
          <label className="flex items-center justify-between cursor-pointer">
            <div>
              <span className="text-sm text-gray-700">Allow analytics</span>
              <p className="text-xs text-gray-500">Allow us to collect analytics to improve your experience</p>
            </div>
            <button
              type="button"
              onClick={() => setSettings({ ...settings, allow_analytics: !settings.allow_analytics })}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.allow_analytics ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.allow_analytics ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
          <label className="flex items-center justify-between cursor-pointer">
            <div>
              <span className="text-sm text-gray-700">Allow cookies</span>
              <p className="text-xs text-gray-500">Use cookies to remember your preferences</p>
            </div>
            <button
              type="button"
              onClick={() => setSettings({ ...settings, allow_cookies: !settings.allow_cookies })}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.allow_cookies ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.allow_cookies ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
        </div>
      </div>

      {/* Profile Visibility */}
      <div className="border border-gray-200 rounded-xl p-4">
        <div className="flex items-center space-x-2 mb-4">
          <Eye className="h-5 w-5 text-gray-500" />
          <h4 className="font-medium text-gray-900">Profile Visibility</h4>
        </div>
        <div className="space-y-3">
          {visibilityOptions.map(option => (
            <label
              key={option.value}
              className={`flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors ${
                settings.profile_visibility === option.value
                  ? 'bg-primary-50 border border-primary-200'
                  : 'hover:bg-gray-50'
              }`}
            >
              <div>
                <span className="text-sm font-medium text-gray-900">{option.label}</span>
                <p className="text-xs text-gray-500">{option.description}</p>
              </div>
              <input
                type="radio"
                name="profile_visibility"
                value={option.value}
                checked={settings.profile_visibility === option.value}
                onChange={(e) => setSettings({ ...settings, profile_visibility: e.target.value })}
                className="h-4 w-4 text-primary-600 focus:ring-primary-500"
              />
            </label>
          ))}
        </div>
      </div>

      {/* Activity Status */}
      <div className="border border-gray-200 rounded-xl p-4">
        <div className="flex items-center space-x-2 mb-4">
          <EyeOff className="h-5 w-5 text-gray-500" />
          <h4 className="font-medium text-gray-900">Activity Status</h4>
        </div>
        <div className="space-y-3">
          <label className="flex items-center justify-between cursor-pointer">
            <div>
              <span className="text-sm text-gray-700">Show last seen</span>
              <p className="text-xs text-gray-500">Allow others to see when you were last active</p>
            </div>
            <button
              type="button"
              onClick={() => setSettings({ ...settings, show_last_seen: !settings.show_last_seen })}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.show_last_seen ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.show_last_seen ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
          <label className="flex items-center justify-between cursor-pointer">
            <div>
              <span className="text-sm text-gray-700">Show activity status</span>
              <p className="text-xs text-gray-500">Show when you're online to your circle</p>
            </div>
            <button
              type="button"
              onClick={() => setSettings({ ...settings, show_activity_status: !settings.show_activity_status })}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.show_activity_status ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.show_activity_status ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
          <label className="flex items-center justify-between cursor-pointer">
            <div>
              <span className="text-sm text-gray-700">Share mood with circle</span>
              <p className="text-xs text-gray-500">Allow your circle members to see your mood entries</p>
            </div>
            <button
              type="button"
              onClick={() => setSettings({ ...settings, show_mood_to_circle: !settings.show_mood_to_circle })}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.show_mood_to_circle ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.show_mood_to_circle ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
        </div>
      </div>

      {/* Data Retention */}
      <div className="border border-gray-200 rounded-xl p-4">
        <div className="flex items-center space-x-2 mb-4">
          <Trash2 className="h-5 w-5 text-gray-500" />
          <h4 className="font-medium text-gray-900">Data Retention</h4>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Keep data for</label>
          <select
            value={settings.data_retention_days}
            onChange={(e) => setSettings({ ...settings, data_retention_days: parseInt(e.target.value) })}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="30">30 days</option>
            <option value="90">90 days</option>
            <option value="180">6 months</option>
            <option value="365">1 year</option>
            <option value="730">2 years</option>
          </select>
          <p className="text-xs text-gray-500 mt-1">Data older than this will be automatically deleted</p>
        </div>
      </div>

      <div className="flex justify-end pt-4 border-t border-gray-200">
        <Button onClick={handleSave} loading={isSaving}>
          <Save className="h-4 w-4 mr-2" />
          Save Privacy Settings
        </Button>
      </div>
    </div>
  )
}

export default PrivacyPreferences