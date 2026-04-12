import React, { useState } from 'react'
import { Bell, BellOff, Clock, Save } from 'lucide-react'
import Button from '../common/Button'
import { preferencesService } from '../../services/preferences'
import { toast } from 'react-hot-toast'

const CheckinReminders = ({ preferences, onUpdate }) => {
  const [enabled, setEnabled] = useState(preferences?.notifications?.push?.daily_checkin ?? true)
  const [reminderTime, setReminderTime] = useState(preferences?.content?.reminder_time || '09:00')
  const [isSaving, setIsSaving] = useState(false)

  const handleSave = async () => {
    setIsSaving(true)
    try {
      await preferencesService.updatePreferences({
        notifications: {
          push: {
            daily_checkin: enabled
          }
        },
        content: {
          reminder_time: reminderTime
        }
      })
      toast.success('Reminder preferences saved')
      onUpdate?.()
    } catch (error) {
      toast.error('Failed to save preferences')
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-2">
          <Bell className="h-5 w-5 text-primary-600" />
          <h3 className="font-semibold text-gray-900">Daily Check-in Reminders</h3>
        </div>
        <button
          onClick={() => setEnabled(!enabled)}
          className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
            enabled ? 'bg-primary-600' : 'bg-gray-200'
          }`}
        >
          <span
            className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
              enabled ? 'translate-x-5' : 'translate-x-0'
            }`}
          />
        </button>
      </div>

      {enabled && (
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center">
              <Clock className="h-4 w-4 mr-2 text-gray-500" />
              Reminder Time
            </label>
            <input
              type="time"
              value={reminderTime}
              onChange={(e) => setReminderTime(e.target.value)}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
            <p className="text-xs text-gray-500 mt-1">
              You'll receive a reminder at this time each day
            </p>
          </div>

          <div className="bg-blue-50 rounded-lg p-3">
            <p className="text-sm text-blue-800">
              💡 Tip: Choose a time when you can take a few minutes to reflect on your day.
            </p>
          </div>
        </div>
      )}

      {!enabled && (
        <div className="bg-gray-50 rounded-lg p-3 text-center">
          <BellOff className="h-8 w-8 text-gray-400 mx-auto mb-2" />
          <p className="text-sm text-gray-500">Reminders are turned off</p>
          <p className="text-xs text-gray-400">You can enable them to get daily check-in prompts</p>
        </div>
      )}

      <div className="mt-4">
        <Button onClick={handleSave} loading={isSaving} className="w-full">
          <Save className="h-4 w-4 mr-2" />
          Save Preferences
        </Button>
      </div>
    </div>
  )
}

export default CheckinReminders