import React, { useState, useEffect } from 'react'
import { Palette, Sun, Moon, Monitor, Check } from 'lucide-react'
import { useTheme } from '../../context/ThemeContext'
import Button from '../common/Button'
import { preferencesService } from '../../services/preferences'
import { toast } from 'react-hot-toast'

const ThemePreferences = ({ preferences, onUpdate }) => {
  const { theme, setThemeMode, isDark } = useTheme()
  const [selectedTheme, setSelectedTheme] = useState(theme)
  const [isSaving, setIsSaving] = useState(false)

  const themes = [
    { id: 'light', name: 'Light', icon: Sun, description: 'Light mode for bright environments' },
    { id: 'dark', name: 'Dark', icon: Moon, description: 'Dark mode for reduced eye strain' },
    { id: 'system', name: 'System', icon: Monitor, description: 'Follow your system preference' },
  ]

  const handleSave = async () => {
    setIsSaving(true)
    try {
      setThemeMode(selectedTheme)
      await preferencesService.updatePreferences({ theme: selectedTheme })
      toast.success('Theme preference saved')
      onUpdate?.()
    } catch (error) {
      toast.error('Failed to save theme preference')
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-semibold text-gray-900 flex items-center">
          <Palette className="h-5 w-5 mr-2 text-primary-600" />
          Appearance
        </h3>
        <p className="text-sm text-gray-500 mt-1">Choose how Ex-Mind looks and feels</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {themes.map(themeOption => (
          <button
            key={themeOption.id}
            onClick={() => setSelectedTheme(themeOption.id)}
            className={`relative p-4 rounded-xl border-2 transition-all text-left ${
              selectedTheme === themeOption.id
                ? 'border-primary-500 bg-primary-50'
                : 'border-gray-200 hover:border-gray-300'
            }`}
          >
            <div className="flex items-start space-x-3">
              <div className={`p-2 rounded-lg ${
                selectedTheme === themeOption.id ? 'bg-primary-100' : 'bg-gray-100'
              }`}>
                <themeOption.icon className={`h-5 w-5 ${
                  selectedTheme === themeOption.id ? 'text-primary-600' : 'text-gray-500'
                }`} />
              </div>
              <div>
                <p className="font-medium text-gray-900">{themeOption.name}</p>
                <p className="text-sm text-gray-500 mt-1">{themeOption.description}</p>
              </div>
            </div>
            {selectedTheme === themeOption.id && (
              <div className="absolute top-4 right-4">
                <Check className="h-5 w-5 text-primary-600" />
              </div>
            )}
          </button>
        ))}
      </div>

      {/* Preview */}
      <div className="border border-gray-200 rounded-xl p-4 bg-gray-50">
        <p className="text-sm font-medium text-gray-700 mb-3">Preview</p>
        <div className={`rounded-lg p-4 ${selectedTheme === 'dark' ? 'bg-gray-900' : 'bg-white'} shadow-sm`}>
          <div className="flex items-center space-x-2 mb-3">
            <div className={`w-8 h-8 rounded-full ${selectedTheme === 'dark' ? 'bg-primary-700' : 'bg-primary-100'} flex items-center justify-center`}>
              <Palette className={`h-4 w-4 ${selectedTheme === 'dark' ? 'text-white' : 'text-primary-600'}`} />
            </div>
            <div>
              <p className={`text-sm font-medium ${selectedTheme === 'dark' ? 'text-white' : 'text-gray-900'}`}>
                Sample Card
              </p>
              <p className={`text-xs ${selectedTheme === 'dark' ? 'text-gray-400' : 'text-gray-500'}`}>
                This is how the app will look with this theme
              </p>
            </div>
          </div>
          <div className={`h-2 w-full rounded-full ${selectedTheme === 'dark' ? 'bg-gray-700' : 'bg-gray-200'} mb-2`}>
            <div className="h-full w-1/3 bg-primary-500 rounded-full" />
          </div>
          <div className={`flex space-x-2`}>
            <div className={`h-6 w-16 rounded ${selectedTheme === 'dark' ? 'bg-primary-700' : 'bg-primary-600'}`} />
            <div className={`h-6 w-16 rounded ${selectedTheme === 'dark' ? 'bg-gray-700' : 'bg-gray-200'}`} />
          </div>
        </div>
      </div>

      <div className="flex justify-end">
        <Button onClick={handleSave} loading={isSaving}>
          Apply Theme
        </Button>
      </div>

      <div className="bg-blue-50 rounded-lg p-4 mt-4">
        <p className="text-sm text-blue-800">
          💡 Tip: Dark mode can help reduce eye strain in low-light environments and save battery on OLED screens.
        </p>
      </div>
    </div>
  )
}

export default ThemePreferences