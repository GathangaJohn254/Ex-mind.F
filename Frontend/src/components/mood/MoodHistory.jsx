import React, { useState } from 'react'
import { Calendar, ChevronDown, ChevronUp, Smile, Battery, Brain, Activity, TrendingUp, TrendingDown } from 'lucide-react'
import { formatDate, formatRelativeTime } from '../../utils/helpers'
import { MOOD_EMOJIS, MOOD_LABELS } from '../../utils/constants'

const MoodHistory = ({ moods, isLoading }) => {
  const [expandedId, setExpandedId] = useState(null)
  const [sortOrder, setSortOrder] = useState('desc')

  if (isLoading) {
    return (
      <div className="animate-pulse space-y-3">
        <div className="h-20 bg-gray-200 rounded-lg"></div>
        <div className="h-20 bg-gray-200 rounded-lg"></div>
        <div className="h-20 bg-gray-200 rounded-lg"></div>
      </div>
    )
  }

  if (!moods?.length) {
    return (
      <div className="text-center py-12 bg-white rounded-xl border border-gray-100">
        <Smile className="h-12 w-12 text-gray-300 mx-auto mb-3" />
        <p className="text-gray-500">No mood entries yet</p>
        <p className="text-sm text-gray-400">Start tracking your mood to see patterns</p>
      </div>
    )
  }

  const sortedMoods = [...moods].sort((a, b) => {
    return sortOrder === 'desc' 
      ? new Date(b.mood_date) - new Date(a.mood_date)
      : new Date(a.mood_date) - new Date(b.mood_date)
  })

  const getMoodChange = (current, previous) => {
    if (!previous) return null
    const diff = current - previous
    if (diff > 0) return { icon: TrendingUp, color: 'text-green-500', text: `+${diff}` }
    if (diff < 0) return { icon: TrendingDown, color: 'text-red-500', text: `${diff}` }
    return { icon: Minus, color: 'text-gray-500', text: '0' }
  }

  return (
    <div className="space-y-3">
      <div className="flex justify-end mb-4">
        <button
          onClick={() => setSortOrder(sortOrder === 'desc' ? 'asc' : 'desc')}
          className="flex items-center space-x-1 text-sm text-gray-500 hover:text-gray-700"
        >
          <Calendar className="h-4 w-4" />
          <span>{sortOrder === 'desc' ? 'Newest First' : 'Oldest First'}</span>
        </button>
      </div>

      {sortedMoods.map((mood, index) => {
        const previousMood = sortedMoods[index + 1]?.overall_mood
        const change = getMoodChange(mood.overall_mood, previousMood)
        const ChangeIcon = change?.icon

        return (
          <div
            key={mood.mood_id}
            className="bg-white rounded-xl border border-gray-100 overflow-hidden"
          >
            <button
              onClick={() => setExpandedId(expandedId === mood.mood_id ? null : mood.mood_id)}
              className="w-full p-4 text-left hover:bg-gray-50 transition-colors"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4">
                  <div className="text-3xl">{MOOD_EMOJIS[mood.overall_mood]}</div>
                  <div>
                    <div className="flex items-center space-x-2">
                      <p className="font-medium text-gray-900">{formatDate(mood.mood_date)}</p>
                      <span className="text-sm text-gray-500">{formatRelativeTime(mood.mood_date)}</span>
                      {change && (
                        <div className={`flex items-center ${change.color}`}>
                          <ChangeIcon className="h-3 w-3 mr-0.5" />
                          <span className="text-xs">{change.text}</span>
                        </div>
                      )}
                    </div>
                    <p className="text-sm text-gray-600 mt-0.5">{MOOD_LABELS[mood.overall_mood]}</p>
                  </div>
                </div>
                <div className="flex items-center space-x-3">
                  <div className="text-right">
                    <p className="text-sm font-medium text-gray-900">{mood.overall_mood}/10</p>
                    {mood.anxiety_level && (
                      <p className="text-xs text-gray-500">Anxiety: {mood.anxiety_level}/10</p>
                    )}
                  </div>
                  {expandedId === mood.mood_id ? (
                    <ChevronUp className="h-5 w-5 text-gray-400" />
                  ) : (
                    <ChevronDown className="h-5 w-5 text-gray-400" />
                  )}
                </div>
              </div>
            </button>

            {expandedId === mood.mood_id && (
              <div className="p-4 pt-0 border-t border-gray-100 bg-gray-50">
                <div className="grid grid-cols-2 gap-4 mb-4">
                  <div className="flex items-center space-x-2">
                    <Smile className="h-4 w-4 text-yellow-500" />
                    <span className="text-sm">Mood: {mood.overall_mood}/10</span>
                  </div>
                  {mood.anxiety_level && (
                    <div className="flex items-center space-x-2">
                      <Brain className="h-4 w-4 text-orange-500" />
                      <span className="text-sm">Anxiety: {mood.anxiety_level}/10</span>
                    </div>
                  )}
                  {mood.stress_level && (
                    <div className="flex items-center space-x-2">
                      <Activity className="h-4 w-4 text-red-500" />
                      <span className="text-sm">Stress: {mood.stress_level}/10</span>
                    </div>
                  )}
                  {mood.energy_level && (
                    <div className="flex items-center space-x-2">
                      <Battery className="h-4 w-4 text-green-500" />
                      <span className="text-sm">Energy: {mood.energy_level}/10</span>
                    </div>
                  )}
                </div>

                {mood.emotions?.length > 0 && (
                  <div className="mb-3">
                    <p className="text-sm font-medium text-gray-700 mb-1">Emotions:</p>
                    <div className="flex flex-wrap gap-1">
                      {mood.emotions.map(emotion => (
                        <span key={emotion} className="px-2 py-1 bg-white text-gray-600 text-xs rounded-full">
                          {emotion}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {mood.notes && (
                  <div className="mt-2">
                    <p className="text-sm text-gray-600 italic">"{mood.notes}"</p>
                  </div>
                )}

                {mood.factors && Object.keys(mood.factors).length > 0 && (
                  <div className="mt-3 pt-2 border-t border-gray-200">
                    <p className="text-xs text-gray-500">Factors: {Object.entries(mood.factors).map(([key, val]) => `${key}: ${val}`).join(', ')}</p>
                  </div>
                )}
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}

export default MoodHistory