import React from 'react'
import { Award, Calendar, Flame, TrendingUp } from 'lucide-react'
import { formatDate } from '../../utils/helpers'

const StreakTracker = ({ currentStreak, longestStreak, history }) => {
  // Get last 30 days of check-ins
  const last30Days = [...Array(30)].map((_, i) => {
    const date = new Date()
    date.setDate(date.getDate() - i)
    return date.toISOString().split('T')[0]
  }).reverse()

  const checkinDates = new Set(history?.map(h => h.checkin_date) || [])

  const getStreakMessage = () => {
    if (currentStreak === 0) return "Start your streak today!"
    if (currentStreak === 1) return "Great start! Keep it going! 🔥"
    if (currentStreak < 7) return `You're on a ${currentStreak} day streak! Keep it up!`
    if (currentStreak < 30) return `Amazing! ${currentStreak} day streak! 🌟`
    return `Incredible! ${currentStreak} day streak! You're unstoppable! 🎉`
  }

  return (
    <div className="space-y-6">
      {/* Streak Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-gradient-to-r from-orange-500 to-red-500 rounded-xl p-6 text-white text-center">
          <Flame className="h-12 w-12 mx-auto mb-3" />
          <p className="text-3xl font-bold">{currentStreak}</p>
          <p className="text-sm opacity-90">Current Streak</p>
          <p className="text-xs mt-2">{getStreakMessage()}</p>
        </div>
        <div className="bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl p-6 text-white text-center">
          <Award className="h-12 w-12 mx-auto mb-3" />
          <p className="text-3xl font-bold">{longestStreak}</p>
          <p className="text-sm opacity-90">Longest Streak</p>
          <p className="text-xs mt-2">Keep pushing to beat your record!</p>
        </div>
      </div>

      {/* Calendar Grid */}
      <div>
        <h3 className="font-semibold text-gray-900 mb-4 flex items-center">
          <Calendar className="h-4 w-4 mr-2 text-gray-500" />
          Last 30 Days
        </h3>
        <div className="grid grid-cols-7 gap-1">
          {['S', 'M', 'T', 'W', 'T', 'F', 'S'].map(day => (
            <div key={day} className="text-center text-xs font-medium text-gray-500 py-1">
              {day}
            </div>
          ))}
          {last30Days.map((date, idx) => {
            const hasCheckin = checkinDates.has(date)
            const isToday = date === new Date().toISOString().split('T')[0]
            return (
              <div
                key={idx}
                className={`aspect-square rounded-lg flex items-center justify-center text-xs transition-colors
                  ${hasCheckin 
                    ? 'bg-green-500 text-white' 
                    : isToday 
                    ? 'bg-primary-100 text-primary-700 border border-primary-300'
                    : 'bg-gray-100 text-gray-400'
                  }`}
                title={`${date}: ${hasCheckin ? 'Checked in' : 'No check-in'}`}
              >
                {new Date(date).getDate()}
              </div>
            )
          })}
        </div>
      </div>

      {/* Milestones */}
      <div className="bg-gray-50 rounded-xl p-4">
        <h3 className="font-semibold text-gray-900 mb-3 flex items-center">
          <TrendingUp className="h-4 w-4 mr-2 text-gray-500" />
          Streak Milestones
        </h3>
        <div className="space-y-2">
          {[7, 14, 30, 60, 100].map(milestone => (
            <div key={milestone} className="flex items-center justify-between">
              <span className="text-sm text-gray-600">{milestone} Day Streak</span>
              <div className="flex-1 mx-4">
                <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-primary-500 rounded-full transition-all"
                    style={{ width: `${Math.min(100, (currentStreak / milestone) * 100)}%` }}
                  />
                </div>
              </div>
              <span className="text-sm font-medium text-gray-700">
                {currentStreak >= milestone ? '✅ Achieved' : `${milestone - currentStreak} to go`}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Tips */}
      <div className="bg-blue-50 rounded-xl p-4">
        <h3 className="font-semibold text-blue-800 mb-2">💡 Tips to Keep Your Streak</h3>
        <ul className="space-y-1 text-sm text-blue-700">
          <li>• Set a daily reminder for the same time each day</li>
          <li>• Make it part of your morning or evening routine</li>
          <li>• Even a quick check-in counts - consistency matters!</li>
          <li>• Celebrate your milestones to stay motivated</li>
        </ul>
      </div>
    </div>
  )
}

export default StreakTracker