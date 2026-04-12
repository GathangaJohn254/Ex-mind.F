import React, { useState } from 'react'
import { useDailyCheckin } from '../../hooks/useDailyCheckin'
import { Heart, Calendar, TrendingUp, Award } from 'lucide-react'
import CheckinForm from './CheckinForm'
import CheckinHistory from './CheckinHistory'
import StreakTracker from './StreakTracker'
import CheckinReminders from './CheckinReminders'
import LoadingSpinner from '../common/LoadingSpinner'

const DailyCheckinPage = () => {
  const {
    todayCheckin,
    hasCheckedInToday,
    wellnessScore,
    history,
    statistics,
    isLoading,
    createCheckin,
    isCreating,
  } = useDailyCheckin()

  const [activeTab, setActiveTab] = useState('checkin')

  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Daily Check-in</h1>
        <p className="text-gray-600 mt-1">Take a moment to reflect on your day</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Today's Wellness</p>
              {hasCheckedInToday ? (
                <p className="text-2xl font-bold text-green-600">{wellnessScore}</p>
              ) : (
                <p className="text-2xl font-bold text-gray-400">--</p>
              )}
            </div>
            <div className="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center">
              <Heart className="h-5 w-5 text-green-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Current Streak</p>
              <p className="text-2xl font-bold text-gray-900">{statistics?.current_streak || 0}</p>
            </div>
            <div className="w-10 h-10 bg-orange-100 rounded-full flex items-center justify-center">
              <Award className="h-5 w-5 text-orange-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Total Check-ins</p>
              <p className="text-2xl font-bold text-gray-900">{statistics?.total_checkins || 0}</p>
            </div>
            <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
              <Calendar className="h-5 w-5 text-blue-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Best Streak</p>
              <p className="text-2xl font-bold text-gray-900">{statistics?.longest_streak || 0}</p>
            </div>
            <div className="w-10 h-10 bg-purple-100 rounded-full flex items-center justify-center">
              <TrendingUp className="h-5 w-5 text-purple-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex space-x-2 border-b border-gray-200">
        <button
          onClick={() => setActiveTab('checkin')}
          className={`px-4 py-2 text-sm font-medium transition-colors ${
            activeTab === 'checkin'
              ? 'text-primary-600 border-b-2 border-primary-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          {hasCheckedInToday ? 'Edit Check-in' : 'Today\'s Check-in'}
        </button>
        <button
          onClick={() => setActiveTab('history')}
          className={`px-4 py-2 text-sm font-medium transition-colors ${
            activeTab === 'history'
              ? 'text-primary-600 border-b-2 border-primary-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          History
        </button>
        <button
          onClick={() => setActiveTab('streak')}
          className={`px-4 py-2 text-sm font-medium transition-colors ${
            activeTab === 'streak'
              ? 'text-primary-600 border-b-2 border-primary-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          Streak
        </button>
        <button
          onClick={() => setActiveTab('settings')}
          className={`px-4 py-2 text-sm font-medium transition-colors ${
            activeTab === 'settings'
              ? 'text-primary-600 border-b-2 border-primary-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          Reminders
        </button>
      </div>

      {/* Content */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        {activeTab === 'checkin' && (
          <CheckinForm
            onSubmit={createCheckin}
            isSubmitting={isCreating}
            initialData={todayCheckin}
          />
        )}

        {activeTab === 'history' && (
          <CheckinHistory history={history} isLoading={isLoading} />
        )}

        {activeTab === 'streak' && (
          <StreakTracker
            currentStreak={statistics?.current_streak}
            longestStreak={statistics?.longest_streak}
            history={history}
          />
        )}

        {activeTab === 'settings' && (
          <CheckinReminders />
        )}
      </div>
    </div>
  )
}

export default DailyCheckinPage