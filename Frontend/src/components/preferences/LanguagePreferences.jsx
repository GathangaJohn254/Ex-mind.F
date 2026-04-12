import React, { useState } from 'react'
import { Globe, Check, Languages } from 'lucide-react'
import { LANGUAGES } from '../../utils/constants'
import Button from '../common/Button'
import { preferencesService } from '../../services/preferences'
import { toast } from 'react-hot-toast'

const LanguagePreferences = ({ preferences, onUpdate }) => {
  const [selectedLanguage, setSelectedLanguage] = useState(preferences?.language || 'en')
  const [isSaving, setIsSaving] = useState(false)

  const handleSave = async () => {
    setIsSaving(true)
    try {
      await preferencesService.updatePreferences({ language: selectedLanguage })
      toast.success('Language preference saved')
      onUpdate?.()
    } catch (error) {
      toast.error('Failed to save language preference')
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-semibold text-gray-900 flex items-center">
          <Globe className="h-5 w-5 mr-2 text-primary-600" />
          Language
        </h3>
        <p className="text-sm text-gray-500 mt-1">Choose your preferred language for the app</p>
      </div>

      <div className="space-y-3">
        {LANGUAGES.map(lang => (
          <label
            key={lang.code}
            className={`flex items-center justify-between p-4 rounded-xl border cursor-pointer transition-all ${
              selectedLanguage === lang.code
                ? 'border-primary-500 bg-primary-50'
                : 'border-gray-200 hover:border-gray-300'
            }`}
          >
            <div className="flex items-center space-x-3">
              <Languages className="h-5 w-5 text-gray-500" />
              <div>
                <p className="font-medium text-gray-900">{lang.name}</p>
                <p className="text-sm text-gray-500">{lang.nativeName}</p>
              </div>
            </div>
            <div className="relative">
              <input
                type="radio"
                name="language"
                value={lang.code}
                checked={selectedLanguage === lang.code}
                onChange={(e) => setSelectedLanguage(e.target.value)}
                className="sr-only"
              />
              {selectedLanguage === lang.code && (
                <Check className="h-5 w-5 text-primary-600" />
              )}
            </div>
          </label>
        ))}
      </div>

      <div className="flex justify-end">
        <Button onClick={handleSave} loading={isSaving}>
          Save Language
        </Button>
      </div>

      <div className="bg-blue-50 rounded-lg p-4 mt-4">
        <p className="text-sm text-blue-800">
          💡 Changing the language will update all text throughout the app immediately.
        </p>
      </div>
    </div>
  )
}

export default LanguagePreferences