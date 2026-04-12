import React, { useState } from 'react'
import { useDailyCheckin } from '../hooks/useDailyCheckin'
import { Heart, Calendar, TrendingUp, Award, Smile, Battery, Brain, Activity, Moon, Droplet } from 'lucide-react'
import CheckinForm from '../components/daily-checkin/CheckinForm'
import CheckinHistory from '../components/daily-checkin/CheckinHistory'
import StreakTracker from '../components/daily-checkin/StreakTracker'
import CheckinReminders from '../components/daily-checkin/CheckinReminders'
import LoadingSpinner from '../components/common/LoadingSpinner'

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
            <Heart className="h-8 w-8 text-green-500" />
          </div>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Current Streak</p>
              <p className="text-2xl font-bold text-gray-900">{statistics?.current_streak || 0}</p>
            </div>
            <Award className="h-8 w-8 text-orange-500" />
          </div>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Total Check-ins</p>
              <p className="text-2xl font-bold text-gray-900">{statistics?.total_checkins || 0}</p>
            </div>
            <Calendar className="h-8 w-8 text-blue-500" />
          </div>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Best Streak</p>
              <p className="text-2xl font-bold text-gray-900">{statistics?.longest_streak || 0}</p>
            </div>
            <TrendingUp className="h-8 w-8 text-purple-500" />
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

      {/* Quick Tips */}
      <div className="bg-blue-50 rounded-xl p-4">
        <h3 className="font-semibold text-blue-800 mb-2">💡 Why Check-in Daily?</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm text-blue-700">
          <div className="flex items-center space-x-2">
            <Smile className="h-4 w-4" />
            <span>Track mood patterns over time</span>
          </div>
          <div className="flex items-center space-x-2">
            <Brain className="h-4 w-4" />
            <span>Identify anxiety triggers</span>
          </div>
          <div className="flex items-center space-x-2">
            <Battery className="h-4 w-4" />
            <span>Monitor energy levels</span>
          </div>
          <div className="flex items-center space-x-2">
            <Moon className="h-4 w-4" />
            <span>Improve sleep quality</span>
          </div>
        </div>
      </div>
    </div>
  )
}

export default DailyCheckinPage