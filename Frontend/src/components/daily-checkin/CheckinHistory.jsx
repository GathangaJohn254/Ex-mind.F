import React, { useState } from 'react'
import { Calendar, ChevronDown, ChevronUp, Smile, Battery, Brain, Activity } from 'lucide-react'
import { formatDate, formatRelativeTime } from '../../utils/helpers'

const CheckinHistory = ({ history, isLoading }) => {
  const [expandedId, setExpandedId] = useState(null)

  const getMoodEmoji = (score) => {
    const emojis = { 1: '😢', 2: '😞', 3: '😕', 4: '😐', 5: '🙂', 6: '😊', 7: '😄', 8: '😃', 9: '🥰', 10: '🤩' }
    return emojis[score] || '😐'
  }

  if (isLoading) {
    return (
      <div className="animate-pulse space-y-3">
        <div className="h-16 bg-gray-200 rounded-lg"></div>
        <div className="h-16 bg-gray-200 rounded-lg"></div>
        <div className="h-16 bg-gray-200 rounded-lg"></div>
      </div>
    )
  }

  if (!history?.length) {
    return (
      <div className="text-center py-12 bg-white rounded-xl border border-gray-100">
        <Calendar className="h-12 w-12 text-gray-300 mx-auto mb-3" />
        <p className="text-gray-500">No check-in history yet</p>
      </div>
    )
  }

  return (
    <div className="space-y-3">
      {history.map((checkin) => (
        <div
          key={checkin.checkin_id}
          className="bg-white rounded-xl border border-gray-100 overflow-hidden"
        >
          <button
            onClick={() => setExpandedId(expandedId === checkin.checkin_id ? null : checkin.checkin_id)}
            className="w-full p-4 text-left hover:bg-gray-50 transition-colors"
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <div className="text-2xl">{getMoodEmoji(checkin.mood_rating)}</div>
                <div>
                  <p className="font-medium text-gray-900">{formatDate(checkin.checkin_date)}</p>
                  <p className="text-sm text-gray-500">{formatRelativeTime(checkin.checkin_date)}</p>
                </div>
              </div>
              <div className="flex items-center space-x-4">
                {checkin.wellness_score && (
                  <span className="text-sm text-primary-600 font-medium">
                    Score: {checkin.wellness_score}
                  </span>
                )}
                {expandedId === checkin.checkin_id ? (
                  <ChevronUp className="h-5 w-5 text-gray-400" />
                ) : (
                  <ChevronDown className="h-5 w-5 text-gray-400" />
                )}
              </div>
            </div>
          </button>

          {expandedId === checkin.checkin_id && (
            <div className="p-4 pt-0 border-t border-gray-100 bg-gray-50">
              <div className="grid grid-cols-2 gap-4 mb-4">
                <div className="flex items-center space-x-2">
                  <Smile className="h-4 w-4 text-yellow-500" />
                  <span className="text-sm">Mood: {checkin.mood_rating}/10</span>
                </div>
                <div className="flex items-center space-x-2">
                  <Battery className="h-4 w-4 text-green-500" />
                  <span className="text-sm">Energy: {checkin.energy_level}/10</span>
                </div>
                <div className="flex items-center space-x-2">
                  <Brain className="h-4 w-4 text-orange-500" />
                  <span className="text-sm">Anxiety: {checkin.anxiety_level}/10</span>
                </div>
                <div className="flex items-center space-x-2">
                  <Activity className="h-4 w-4 text-red-500" />
                  <span className="text-sm">Stress: {checkin.stress_level}/10</span>
                </div>
              </div>

              {checkin.sleep_quality && (
                <div className="mb-2">
                  <span className="text-sm text-gray-500">Sleep Quality:</span>
                  <span className="ml-2 text-sm">{checkin.sleep_quality}/10</span>
                </div>
              )}

              {checkin.gratitude_entries?.filter(g => g).length > 0 && (
                <div className="mb-3">
                  <p className="text-sm font-medium text-gray-700 mb-1">Grateful for:</p>
                  <ul className="list-disc list-inside text-sm text-gray-600">
                    {checkin.gratitude_entries.filter(g => g).map((entry, i) => (
                      <li key={i}>{entry}</li>
                    ))}
                  </ul>
                </div>
              )}

              {checkin.wins && (
                <div className="mb-2">
                  <p className="text-sm font-medium text-green-700">✓ What went well:</p>
                  <p className="text-sm text-gray-600 ml-4">{checkin.wins}</p>
                </div>
              )}

              {checkin.challenges && (
                <div className="mb-2">
                  <p className="text-sm font-medium text-red-700">⚠️ Challenges:</p>
                  <p className="text-sm text-gray-600 ml-4">{checkin.challenges}</p>
                </div>
              )}

              {checkin.notes && (
                <div className="mt-2 pt-2 border-t border-gray-200">
                  <p className="text-sm text-gray-500">Notes: {checkin.notes}</p>
                </div>
              )}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}

export default CheckinHistory