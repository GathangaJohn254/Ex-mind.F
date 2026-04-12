import React from 'react'
import { Link } from 'react-router-dom'
import { Smile, TrendingUp } from 'lucide-react'
import { MOOD_EMOJIS } from '../../utils/constants'

const MoodWidget = ({ moods, averageMood, isLoading }) => {
  if (isLoading) {
    return (
      <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
        <div className="animate-pulse">
          <div className="h-4 bg-gray-200 rounded w-1/3 mb-4"></div>
          <div className="h-8 bg-gray-200 rounded w-1/2 mb-2"></div>
          <div className="h-4 bg-gray-200 rounded w-2/3"></div>
        </div>
      </div>
    )
  }

  const recentMoods = moods?.slice(0, 5) || []

  return (
    <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-2">
          <Smile className="h-5 w-5 text-primary-600" />
          <h3 className="font-semibold text-gray-900">Mood Trend</h3>
        </div>
        <Link to="/mood" className="text-sm text-primary-600 hover:text-primary-700">
          View All
        </Link>
      </div>

      <div className="flex items-baseline justify-between mb-4">
        <div>
          <p className="text-3xl font-bold text-gray-900">{averageMood || '-'}/10</p>
          <p className="text-sm text-gray-500">Average Mood</p>
        </div>
        <div className="flex items-center text-green-600">
          <TrendingUp className="h-4 w-4 mr-1" />
          <span className="text-sm">+0.5</span>
        </div>
      </div>

      <div className="space-y-2">
        {recentMoods.map((mood, index) => (
          <div key={index} className="flex items-center justify-between text-sm">
            <span className="text-gray-500">{new Date(mood.mood_date).toLocaleDateString()}</span>
            <div className="flex items-center space-x-2">
              <span className="text-lg">{MOOD_EMOJIS[mood.overall_mood]}</span>
              <span className="font-medium text-gray-700">{mood.overall_mood}/10</span>
            </div>
          </div>
        ))}
      </div>

      {recentMoods.length === 0 && (
        <p className="text-center text-gray-500 py-4">No mood entries yet</p>
      )}
    </div>
  )
}

export default MoodWidget