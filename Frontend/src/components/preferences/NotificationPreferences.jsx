import React, { useState } from 'react'
import { Bell, Mail, Smartphone, Moon, Save, Volume2, VolumeX } from 'lucide-react'
import Button from '../common/Button'
import { preferencesService } from '../../services/preferences'
import { toast } from 'react-hot-toast'

const NotificationPreferences = ({ preferences, onUpdate }) => {
  const [settings, setSettings] = useState({
    email: {
      daily_reminder: preferences?.notifications?.email?.daily_reminder ?? true,
      weekly_summary: preferences?.notifications?.email?.weekly_summary ?? true,
      crisis_alert: preferences?.notifications?.email?.crisis_alert ?? true,
      booking_confirmation: preferences?.notifications?.email?.booking_confirmation ?? true,
      donation_receipt: preferences?.notifications?.email?.donation_receipt ?? true,
      marketing: preferences?.notifications?.email?.marketing ?? false,
    },
    push: {
      daily_checkin: preferences?.notifications?.push?.daily_checkin ?? true,
      mood_reminder: preferences?.notifications?.push?.mood_reminder ?? true,
      crisis_alert: preferences?.notifications?.push?.crisis_alert ?? true,
      message_received: preferences?.notifications?.push?.message_received ?? true,
      booking_reminder: preferences?.notifications?.push?.booking_reminder ?? true,
    },
    quiet_hours: {
      enabled: preferences?.notifications?.quiet_hours?.enabled ?? false,
      start: preferences?.notifications?.quiet_hours?.start ?? '22:00',
      end: preferences?.notifications?.quiet_hours?.end ?? '08:00',
    },
  })
  const [isSaving, setIsSaving] = useState(false)

  const handleSave = async () => {
    setIsSaving(true)
    try {
      await preferencesService.updatePreferences({
        notifications: settings
      })
      toast.success('Notification preferences saved')
      onUpdate?.()
    } catch (error) {
      toast.error('Failed to save preferences')
    } finally {
      setIsSaving(false)
    }
  }

  const toggleEmail = (key) => {
    setSettings({
      ...settings,
      email: { ...settings.email, [key]: !settings.email[key] }
    })
  }

  const togglePush = (key) => {
    setSettings({
      ...settings,
      push: { ...settings.push, [key]: !settings.push[key] }
    })
  }

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-semibold text-gray-900 flex items-center">
          <Bell className="h-5 w-5 mr-2 text-primary-600" />
          Notification Preferences
        </h3>
        <p className="text-sm text-gray-500 mt-1">Control how you receive notifications</p>
      </div>

      {/* Email Notifications */}
      <div className="border border-gray-200 rounded-xl p-4">
        <div className="flex items-center space-x-2 mb-4">
          <Mail className="h-5 w-5 text-gray-500" />
          <h4 className="font-medium text-gray-900">Email Notifications</h4>
        </div>
        <div className="space-y-3">
          <label className="flex items-center justify-between cursor-pointer">
            <span className="text-sm text-gray-700">Daily check-in reminders</span>
            <button
              type="button"
              onClick={() => toggleEmail('daily_reminder')}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.email.daily_reminder ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.email.daily_reminder ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
          <label className="flex items-center justify-between cursor-pointer">
            <span className="text-sm text-gray-700">Weekly summary</span>
            <button
              type="button"
              onClick={() => toggleEmail('weekly_summary')}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.email.weekly_summary ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.email.weekly_summary ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
          <label className="flex items-center justify-between cursor-pointer">
            <span className="text-sm text-gray-700">Crisis alerts</span>
            <button
              type="button"
              onClick={() => toggleEmail('crisis_alert')}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.email.crisis_alert ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.email.crisis_alert ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
          <label className="flex items-center justify-between cursor-pointer">
            <span className="text-sm text-gray-700">Booking confirmations</span>
            <button
              type="button"
              onClick={() => toggleEmail('booking_confirmation')}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.email.booking_confirmation ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.email.booking_confirmation ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
          <label className="flex items-center justify-between cursor-pointer">
            <span className="text-sm text-gray-700">Marketing & updates</span>
            <button
              type="button"
              onClick={() => toggleEmail('marketing')}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.email.marketing ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.email.marketing ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
        </div>
      </div>

      {/* Push Notifications */}
      <div className="border border-gray-200 rounded-xl p-4">
        <div className="flex items-center space-x-2 mb-4">
          <Smartphone className="h-5 w-5 text-gray-500" />
          <h4 className="font-medium text-gray-900">Push Notifications</h4>
        </div>
        <div className="space-y-3">
          <label className="flex items-center justify-between cursor-pointer">
            <span className="text-sm text-gray-700">Daily check-in reminders</span>
            <button
              type="button"
              onClick={() => togglePush('daily_checkin')}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.push.daily_checkin ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.push.daily_checkin ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
          <label className="flex items-center justify-between cursor-pointer">
            <span className="text-sm text-gray-700">Mood tracking reminders</span>
            <button
              type="button"
              onClick={() => togglePush('mood_reminder')}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.push.mood_reminder ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.push.mood_reminder ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
          <label className="flex items-center justify-between cursor-pointer">
            <span className="text-sm text-gray-700">Crisis alerts (immediate)</span>
            <button
              type="button"
              onClick={() => togglePush('crisis_alert')}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.push.crisis_alert ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.push.crisis_alert ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
          <label className="flex items-center justify-between cursor-pointer">
            <span className="text-sm text-gray-700">New messages</span>
            <button
              type="button"
              onClick={() => togglePush('message_received')}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.push.message_received ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.push.message_received ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
          <label className="flex items-center justify-between cursor-pointer">
            <span className="text-sm text-gray-700">Booking reminders</span>
            <button
              type="button"
              onClick={() => togglePush('booking_reminder')}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.push.booking_reminder ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.push.booking_reminder ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>
        </div>
      </div>

      {/* Quiet Hours */}
      <div className="border border-gray-200 rounded-xl p-4">
        <div className="flex items-center space-x-2 mb-4">
          <Moon className="h-5 w-5 text-gray-500" />
          <h4 className="font-medium text-gray-900">Quiet Hours</h4>
        </div>
        <div className="space-y-4">
          <label className="flex items-center justify-between cursor-pointer">
            <span className="text-sm text-gray-700">Enable quiet hours</span>
            <button
              type="button"
              onClick={() => setSettings({
                ...settings,
                quiet_hours: { ...settings.quiet_hours, enabled: !settings.quiet_hours.enabled }
              })}
              className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                settings.quiet_hours.enabled ? 'bg-primary-600' : 'bg-gray-200'
              }`}
            >
              <span className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                settings.quiet_hours.enabled ? 'translate-x-5' : 'translate-x-0'
              }`} />
            </button>
          </label>

          {settings.quiet_hours.enabled && (
            <div className="grid grid-cols-2 gap-4 pt-2">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Start Time</label>
                <input
                  type="time"
                  value={settings.quiet_hours.start}
                  onChange={(e) => setSettings({
                    ...settings,
                    quiet_hours: { ...settings.quiet_hours, start: e.target.value }
                  })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">End Time</label>
                <input
                  type="time"
                  value={settings.quiet_hours.end}
                  onChange={(e) => setSettings({
                    ...settings,
                    quiet_hours: { ...settings.quiet_hours, end: e.target.value }
                  })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                />
              </div>
            </div>
          )}
        </div>
        <p className="text-xs text-gray-500 mt-3">
          During quiet hours, notifications will be silenced. Crisis alerts will still be delivered.
        </p>
      </div>

      <div className="flex justify-end">
        <Button onClick={handleSave} loading={isSaving}>
          <Save className="h-4 w-4 mr-2" />
          Save Preferences
        </Button>
      </div>
    </div>
  )
}

export default NotificationPreferences