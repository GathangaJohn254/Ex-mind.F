import React, { useState } from 'react'
import { Eye, BookOpen, AlertTriangle, Calendar, Users, MessageSquare } from 'lucide-react'
import Button from '../common/Button'

const PermissionSettings = ({ member, onSave, onCancel }) => {
  const [permissions, setPermissions] = useState({
    view_mood: member?.permissions?.view_mood || false,
    view_journal: member?.permissions?.view_journal || false,
    view_checkins: member?.permissions?.view_checkins || false,
    view_progress: member?.permissions?.view_progress || false,
    receive_crisis_alerts: member?.permissions?.receive_crisis_alerts !== false,
    view_profile: member?.permissions?.view_profile !== false,
    send_messages: member?.permissions?.send_messages !== false,
  })

  const permissionOptions = [
    {
      key: 'view_mood',
      label: 'View Mood Entries',
      description: 'Allow seeing your mood tracking data',
      icon: Eye,
    },
    {
      key: 'view_journal',
      label: 'View Journal Entries',
      description: 'Allow reading your journal entries',
      icon: BookOpen,
    },
    {
      key: 'view_checkins',
      label: 'View Daily Check-ins',
      description: 'Allow seeing your daily wellness check-ins',
      icon: Calendar,
    },
    {
      key: 'view_progress',
      label: 'View Progress',
      description: 'Allow seeing your wellness progress',
      icon: Users,
    },
    {
      key: 'receive_crisis_alerts',
      label: 'Receive Crisis Alerts',
      description: 'Get notified if you\'re in crisis',
      icon: AlertTriangle,
    },
    {
      key: 'send_messages',
      label: 'Send Messages',
      description: 'Allow sending messages through the circle',
      icon: MessageSquare,
    },
  ]

  const handleToggle = (key) => {
    setPermissions(prev => ({ ...prev, [key]: !prev[key] }))
  }

  const handleSave = () => {
    onSave?.(permissions)
  }

  return (
    <div className="space-y-4">
      <p className="text-sm text-gray-600">
        Control what <span className="font-medium">{member?.name}</span> can see and do in your support circle.
      </p>

      <div className="space-y-3">
        {permissionOptions.map((option) => (
          <label
            key={option.key}
            className="flex items-start justify-between p-3 bg-gray-50 rounded-lg cursor-pointer hover:bg-gray-100 transition-colors"
          >
            <div className="flex items-start space-x-3">
              <div className="mt-0.5">
                <option.icon className="h-5 w-5 text-gray-500" />
              </div>
              <div>
                <p className="font-medium text-gray-900">{option.label}</p>
                <p className="text-sm text-gray-500">{option.description}</p>
              </div>
            </div>
            <div className="ml-4">
              <button
                type="button"
                onClick={() => handleToggle(option.key)}
                className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${
                  permissions[option.key] ? 'bg-primary-600' : 'bg-gray-200'
                }`}
              >
                <span
                  className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                    permissions[option.key] ? 'translate-x-5' : 'translate-x-0'
                  }`}
                />
              </button>
            </div>
          </label>
        ))}
      </div>

      <div className="flex justify-end space-x-3 pt-4 border-t border-gray-100">
        <Button variant="outline" onClick={onCancel}>
          Cancel
        </Button>
        <Button onClick={handleSave}>
          Save Permissions
        </Button>
      </div>
    </div>
  )
}

export default PermissionSettings