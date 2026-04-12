import React, { useState } from 'react'
import { Smile, Battery, Heart, Brain, Moon, Droplet, Activity } from 'lucide-react'
import Button from '../common/Button'

const CheckinForm = ({ onSubmit, isSubmitting, initialData }) => {
  const [formData, setFormData] = useState({
    mood_rating: initialData?.mood_rating || 5,
    energy_level: initialData?.energy_level || 5,
    anxiety_level: initialData?.anxiety_level || 5,
    stress_level: initialData?.stress_level || 5,
    sleep_quality: initialData?.sleep_quality || 5,
    sleep_hours: initialData?.sleep_hours || 7,
    physical_feeling: initialData?.physical_feeling || 5,
    exercise_minutes: initialData?.exercise_minutes || 0,
    water_intake: initialData?.water_intake || 4,
    gratitude_entries: initialData?.gratitude_entries || ['', '', ''],
    wins: initialData?.wins || '',
    challenges: initialData?.challenges || '',
    notes: initialData?.notes || '',
  })

  const updateGratitude = (index, value) => {
    const newEntries = [...formData.gratitude_entries]
    newEntries[index] = value
    setFormData({ ...formData, gratitude_entries: newEntries })
  }

  const getMoodEmoji = (score) => {
    const emojis = { 1: '😢', 2: '😞', 3: '😕', 4: '😐', 5: '🙂', 6: '😊', 7: '😄', 8: '😃', 9: '🥰', 10: '🤩' }
    return emojis[score] || '😐'
  }

  const getMoodLabel = (score) => {
    const labels = { 1: 'Very Bad', 2: 'Bad', 3: 'Poor', 4: 'Fair', 5: 'Okay', 6: 'Good', 7: 'Very Good', 8: 'Great', 9: 'Excellent', 10: 'Amazing' }
    return labels[score] || 'Okay'
  }

  return (
    <form onSubmit={(e) => { e.preventDefault(); onSubmit(formData) }} className="space-y-6">
      {/* Mood */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center">
          <Smile className="h-4 w-4 mr-2 text-yellow-500" />
          How are you feeling today?
        </label>
        <div className="flex items-center space-x-4">
          <input
            type="range"
            min="1"
            max="10"
            value={formData.mood_rating}
            onChange={(e) => setFormData({ ...formData, mood_rating: parseInt(e.target.value) })}
            className="flex-1"
          />
          <span className="text-2xl">{getMoodEmoji(formData.mood_rating)}</span>
          <span className="text-sm font-medium text-gray-600 min-w-[60px]">{getMoodLabel(formData.mood_rating)}</span>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        {/* Energy */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center">
            <Battery className="h-4 w-4 mr-2 text-green-500" />
            Energy Level
          </label>
          <input
            type="range"
            min="1"
            max="10"
            value={formData.energy_level}
            onChange={(e) => setFormData({ ...formData, energy_level: parseInt(e.target.value) })}
            className="w-full"
          />
          <p className="text-xs text-gray-500 mt-1">{formData.energy_level}/10</p>
        </div>

        {/* Anxiety */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center">
            <Brain className="h-4 w-4 mr-2 text-orange-500" />
            Anxiety Level
          </label>
          <input
            type="range"
            min="1"
            max="10"
            value={formData.anxiety_level}
            onChange={(e) => setFormData({ ...formData, anxiety_level: parseInt(e.target.value) })}
            className="w-full"
          />
          <p className="text-xs text-gray-500 mt-1">{formData.anxiety_level}/10</p>
        </div>

        {/* Stress */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center">
            <Activity className="h-4 w-4 mr-2 text-red-500" />
            Stress Level
          </label>
          <input
            type="range"
            min="1"
            max="10"
            value={formData.stress_level}
            onChange={(e) => setFormData({ ...formData, stress_level: parseInt(e.target.value) })}
            className="w-full"
          />
          <p className="text-xs text-gray-500 mt-1">{formData.stress_level}/10</p>
        </div>

        {/* Sleep Quality */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center">
            <Moon className="h-4 w-4 mr-2 text-indigo-500" />
            Sleep Quality
          </label>
          <input
            type="range"
            min="1"
            max="10"
            value={formData.sleep_quality}
            onChange={(e) => setFormData({ ...formData, sleep_quality: parseInt(e.target.value) })}
            className="w-full"
          />
          <p className="text-xs text-gray-500 mt-1">{formData.sleep_quality}/10</p>
        </div>
      </div>

      {/* Sleep Hours & Water */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Sleep Hours</label>
          <input
            type="number"
            step="0.5"
            value={formData.sleep_hours}
            onChange={(e) => setFormData({ ...formData, sleep_hours: parseFloat(e.target.value) })}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1 flex items-center">
            <Droplet className="h-4 w-4 mr-2 text-blue-500" />
            Water Intake (glasses)
          </label>
          <input
            type="number"
            value={formData.water_intake}
            onChange={(e) => setFormData({ ...formData, water_intake: parseInt(e.target.value) })}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>
      </div>

      {/* Exercise */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Exercise (minutes)</label>
        <input
          type="number"
          value={formData.exercise_minutes}
          onChange={(e) => setFormData({ ...formData, exercise_minutes: parseInt(e.target.value) })}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
        />
      </div>

      {/* Gratitude */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center">
          <Heart className="h-4 w-4 mr-2 text-pink-500" />
          Three things I'm grateful for
        </label>
        <div className="space-y-2">
          {[0, 1, 2].map((i) => (
            <input
              key={i}
              type="text"
              value={formData.gratitude_entries[i]}
              onChange={(e) => updateGratitude(i, e.target.value)}
              placeholder={`I'm grateful for...`}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          ))}
        </div>
      </div>

      {/* Wins & Challenges */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">What went well today?</label>
          <textarea
            value={formData.wins}
            onChange={(e) => setFormData({ ...formData, wins: e.target.value })}
            rows={3}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            placeholder="I'm proud of..."
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">What was challenging?</label>
          <textarea
            value={formData.challenges}
            onChange={(e) => setFormData({ ...formData, challenges: e.target.value })}
            rows={3}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            placeholder="I found it difficult to..."
          />
        </div>
      </div>

      {/* Notes */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Additional Notes</label>
        <textarea
          value={formData.notes}
          onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
          rows={2}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          placeholder="Anything else you'd like to share..."
        />
      </div>

      <Button type="submit" loading={isSubmitting} className="w-full">
        Save Check-in
      </Button>
    </form>
  )
}

export default CheckinForm