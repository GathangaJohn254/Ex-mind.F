import React, { useState, useEffect } from 'react'
import { Smile, Battery, Brain, Activity, Save, Loader2 } from 'lucide-react'
import { MOOD_EMOJIS, MOOD_LABELS, EMOTIONS } from '../../utils/constants'
import Button from '../common/Button'
import { useMood } from '../../hooks/useMood'

const MoodTracker = ({ onSuccess }) => {
  const { createMood, isCreating } = useMood()
  const [formData, setFormData] = useState({
    overall_mood: 5,
    anxiety_level: 5,
    stress_level: 5,
    energy_level: 5,
    emotions: [],
    notes: '',
  })

  const handleSubmit = async (e) => {
    e.preventDefault()
    const result = await createMood(formData)
    if (result?.success) {
      onSuccess?.()
      // Reset form
      setFormData({
        overall_mood: 5,
        anxiety_level: 5,
        stress_level: 5,
        energy_level: 5,
        emotions: [],
        notes: '',
      })
    }
  }

  const toggleEmotion = (emotion) => {
    setFormData(prev => ({
      ...prev,
      emotions: prev.emotions.includes(emotion)
        ? prev.emotions.filter(e => e !== emotion)
        : [...prev.emotions, emotion]
    }))
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Overall Mood */}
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
            value={formData.overall_mood}
            onChange={(e) => setFormData({ ...formData, overall_mood: parseInt(e.target.value) })}
            className="flex-1"
          />
          <span className="text-2xl">{MOOD_EMOJIS[formData.overall_mood]}</span>
          <span className="text-sm font-medium text-gray-600 w-20">{MOOD_LABELS[formData.overall_mood]}</span>
        </div>
      </div>

      {/* Anxiety & Stress */}
      <div className="grid grid-cols-2 gap-4">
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
      </div>

      {/* Energy Level */}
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

      {/* Emotions */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">What emotions are you feeling?</label>
        <div className="flex flex-wrap gap-2">
          {EMOTIONS.map(emotion => (
            <button
              key={emotion}
              type="button"
              onClick={() => toggleEmotion(emotion)}
              className={`px-3 py-1.5 rounded-full text-sm capitalize transition-colors ${
                formData.emotions.includes(emotion)
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {emotion}
            </button>
          ))}
        </div>
      </div>

      {/* Notes */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">Notes (Optional)</label>
        <textarea
          value={formData.notes}
          onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
          rows={3}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          placeholder="What's on your mind? Anything you want to remember about today?"
        />
      </div>

      <Button type="submit" loading={isCreating} className="w-full">
        <Save className="h-4 w-4 mr-2" />
        Save Mood Entry
      </Button>
    </form>
  )
}

export default MoodTracker