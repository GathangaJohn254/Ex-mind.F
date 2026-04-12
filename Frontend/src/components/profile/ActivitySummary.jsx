import React from 'react'
import { TrendingUp, Smile, BookOpen, Calendar, Award, Flame, Clock } from 'lucide-react'
import { formatDate } from '../../utils/helpers'

const ActivitySummary = ({ stats }) => {
  const activityData = [
    {
      label: 'Total Mood Entries',
      value: stats?.mood_entries || 0,
      icon: Smile,
      color: 'text-yellow-500',
      bg: 'bg-yellow-50',
    },
    {
      label: 'Journal Entries',
      value: stats?.journal_entries || 0,
      icon: BookOpen,
      color: 'text-blue-500',
      bg: 'bg-blue-50',
    },
    {
      label: 'Daily Check-ins',
      value: stats?.daily_checkins || 0,
      icon: Calendar,
      color: 'text-green-500',
      bg: 'bg-green-50',
    },
    {
      label: 'Current Streak',
      value: stats?.current_streak || 0,
      icon: Flame,
      color: 'text-orange-500',
      bg: 'bg-orange-50',
      suffix: 'days',
    },
    {
      label: 'Longest Streak',
      value: stats?.longest_streak || 0,
      icon: Award,
      color: 'text-purple-500',
      bg: 'bg-purple-50',
      suffix: 'days',
    },
    {
      label: 'Days Active',
      value: stats?.days_active || 0,
      icon: Clock,
      color: 'text-teal-500',
      bg: 'bg-teal-50',
      suffix: 'days',
    },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-semibold text-gray-900 flex items-center">
          <TrendingUp className="h-5 w-5 mr-2 text-primary-600" />
          Activity Summary
        </h3>
        <p className="text-sm text-gray-500 mt-1">Your engagement and progress at a glance</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {activityData.map((item, index) => (
          <div key={index} className={`${item.bg} rounded-xl p-4`}>
            <div className="flex items-center justify-between mb-2">
              <item.icon className={`h-6 w-6 ${item.color}`} />
              <span className="text-2xl font-bold text-gray-900">
                {item.value}
                {item.suffix && <span className="text-sm ml-1 text-gray-500">{item.suffix}</span>}
              </span>
            </div>
            <p className="text-sm text-gray-600">{item.label}</p>
          </div>
        ))}
      </div>

      {/* Average Mood Card */}
      {stats?.avg_mood > 0 && (
        <div className="bg-gradient-to-r from-primary-500 to-secondary-500 rounded-xl p-4 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm opacity-90">Average Mood Score</p>
              <p className="text-3xl font-bold">{stats.avg_mood}/10</p>
              <p className="text-xs opacity-80 mt-1">Based on {stats.mood_entries} entries</p>
            </div>
            <Smile className="h-12 w-12 opacity-80" />
          </div>
        </div>
      )}

      {/* Achievement Badges */}
      {stats?.achievements?.length > 0 && (
        <div className="border border-gray-200 rounded-xl p-4">
          <h4 className="font-medium text-gray-900 mb-3">Achievements</h4>
          <div className="flex flex-wrap gap-2">
            {stats.achievements.map((achievement, index) => (
              <div
                key={index}
                className="flex items-center space-x-2 px-3 py-2 bg-gray-50 rounded-lg"
                title={achievement.description}
              >
                <Award className="h-4 w-4 text-yellow-500" />
                <span className="text-sm text-gray-700">{achievement.name}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default ActivitySummary