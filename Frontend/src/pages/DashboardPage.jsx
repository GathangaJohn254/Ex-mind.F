import React, { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext'
import { useQuery } from 'react-query'
import { Link } from 'react-router-dom'
import { 
  Smile, BookOpen, Calendar, Heart, TrendingUp, 
  ChevronRight, AlertTriangle, Activity, Users 
} from 'lucide-react'
import { moodService } from '../services/mood'
import { dailyCheckinService } from '../services/daily-checkin'
import { formatRelativeTime } from '../utils/helpers'

const DashboardPage = () => {
  const { user } = useAuth()
  const [greeting, setGreeting] = useState('')

  useEffect(() => {
    const hour = new Date().getHours()
    if (hour < 12) setGreeting('Good morning')
    else if (hour < 17) setGreeting('Good afternoon')
    else setGreeting('Good evening')
  }, [])

  const { data: moodData, isLoading: moodLoading } = useQuery(
    'recentMoods',
    () => moodService.getMoodHistory(7),
    { enabled: !!user }
  )

  const { data: checkinData, isLoading: checkinLoading } = useQuery(
    'recentCheckins',
    () => dailyCheckinService.getCheckinHistory(7),
    { enabled: !!user }
  )

  const recentMoods = moodData?.history?.slice(0, 7) || []
  const recentCheckins = checkinData?.history?.slice(0, 5) || []

  const getMoodEmoji = (score) => {
    const emojis = { 1: '😢', 2: '😞', 3: '😕', 4: '😐', 5: '🙂', 6: '😊', 7: '😄', 8: '😃', 9: '🥰', 10: '🤩' }
    return emojis[score] || '😐'
  }

  return (
    <div className="space-y-6">
      {/* Welcome Section */}
      <div className="bg-gradient-to-r from-primary-600 to-secondary-600 rounded-2xl p-6 text-white">
        <h1 className="text-2xl font-bold">
          {greeting}, {user?.first_name}! 👋
        </h1>
        <p className="mt-2 text-white/80">
          How are you feeling today? Remember, you're not alone.
        </p>
        <Link
          to="/daily-checkin"
          className="inline-flex items-center mt-4 px-4 py-2 bg-white/20 rounded-lg hover:bg-white/30 transition-colors"
        >
          <Heart className="h-4 w-4 mr-2" />
          Check in now
          <ChevronRight className="h-4 w-4 ml-1" />
        </Link>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Current Streak</p>
              <p className="text-2xl font-bold text-gray-900">
                {checkinData?.statistics?.current_streak || 0}
              </p>
            </div>
            <div className="w-10 h-10 bg-orange-100 rounded-full flex items-center justify-center">
              <Activity className="h-5 w-5 text-orange-600" />
            </div>
          </div>
          <p className="text-xs text-gray-500 mt-2">days of consistent check-ins</p>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Avg. Mood</p>
              <p className="text-2xl font-bold text-gray-900">
                {moodData?.statistics?.avg_mood || '-'}
              </p>
            </div>
            <div className="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center">
              <Smile className="h-5 w-5 text-green-600" />
            </div>
          </div>
          <p className="text-xs text-gray-500 mt-2">last 7 days</p>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Journal Entries</p>
              <p className="text-2xl font-bold text-gray-900">
                {moodData?.statistics?.journal_count || 0}
              </p>
            </div>
            <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
              <BookOpen className="h-5 w-5 text-blue-600" />
            </div>
          </div>
          <p className="text-xs text-gray-500 mt-2">total reflections</p>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Circle Members</p>
              <p className="text-2xl font-bold text-gray-900">3</p>
            </div>
            <div className="w-10 h-10 bg-purple-100 rounded-full flex items-center justify-center">
              <Users className="h-5 w-5 text-purple-600" />
            </div>
          </div>
          <p className="text-xs text-gray-500 mt-2">in your support circle</p>
        </div>
      </div>

      {/* Recent Moods */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">Recent Moods</h2>
          <Link to="/mood" className="text-sm text-primary-600 hover:text-primary-700">
            View All
          </Link>
        </div>
        {moodLoading ? (
          <div className="flex justify-center py-8">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>
        ) : recentMoods.length > 0 ? (
          <div className="space-y-3">
            {recentMoods.map((mood) => (
              <div key={mood.mood_id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center space-x-3">
                  <span className="text-2xl">{getMoodEmoji(mood.overall_mood)}</span>
                  <div>
                    <p className="font-medium text-gray-900">{mood.overall_mood}/10</p>
                    <p className="text-sm text-gray-500">{formatRelativeTime(mood.created_at)}</p>
                  </div>
                </div>
                {mood.notes && (
                  <p className="text-sm text-gray-600 max-w-md truncate">{mood.notes}</p>
                )}
              </div>
            ))}
          </div>
        ) : (
          <p className="text-center text-gray-500 py-8">No mood entries yet. Start tracking your mood!</p>
        )}
      </div>

      {/* Recent Check-ins & Quick Actions */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Check-ins */}
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Recent Check-ins</h2>
            <Link to="/daily-checkin" className="text-sm text-primary-600 hover:text-primary-700">
              View All
            </Link>
          </div>
          {checkinLoading ? (
            <div className="flex justify-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
            </div>
          ) : recentCheckins.length > 0 ? (
            <div className="space-y-3">
              {recentCheckins.map((checkin) => (
                <div key={checkin.checkin_id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div>
                    <p className="font-medium text-gray-900">{formatRelativeTime(checkin.checkin_date)}</p>
                    <div className="flex items-center space-x-2 mt-1">
                      <span className="text-sm text-gray-500">Mood: {checkin.mood_rating}/10</span>
                      <span className="text-sm text-gray-500">•</span>
                      <span className="text-sm text-gray-500">Energy: {checkin.energy_level}/10</span>
                    </div>
                  </div>
                  {checkin.wellness_score && (
                    <div className="text-right">
                      <p className="text-sm text-gray-500">Wellness Score</p>
                      <p className="font-semibold text-primary-600">{checkin.wellness_score}</p>
                    </div>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <p className="text-center text-gray-500 py-8">No check-ins yet. Start your daily check-in!</p>
          )}
        </div>

        {/* Quick Actions */}
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
          <div className="grid grid-cols-2 gap-4">
            <Link
              to="/chat"
              className="p-4 bg-gradient-to-br from-primary-50 to-primary-100 rounded-xl hover:shadow-md transition-shadow"
            >
              <MessageCircle className="h-8 w-8 text-primary-600 mb-2" />
              <p className="font-medium text-gray-900">Chat with AI</p>
              <p className="text-sm text-gray-600">Get support anytime</p>
            </Link>
            <Link
              to="/journal"
              className="p-4 bg-gradient-to-br from-purple-50 to-purple-100 rounded-xl hover:shadow-md transition-shadow"
            >
              <BookOpen className="h-8 w-8 text-purple-600 mb-2" />
              <p className="font-medium text-gray-900">Write Journal</p>
              <p className="text-sm text-gray-600">Express your thoughts</p>
            </Link>
            <Link
              to="/therapeutic"
              className="p-4 bg-gradient-to-br from-green-50 to-green-100 rounded-xl hover:shadow-md transition-shadow"
            >
              <Heart className="h-8 w-8 text-green-600 mb-2" />
              <p className="font-medium text-gray-900">Coping Tools</p>
              <p className="text-sm text-gray-600">Breathing exercises</p>
            </Link>
            <Link
              to="/donations"
              className="p-4 bg-gradient-to-br from-yellow-50 to-yellow-100 rounded-xl hover:shadow-md transition-shadow"
            >
              <TrendingUp className="h-8 w-8 text-yellow-600 mb-2" />
              <p className="font-medium text-gray-900">Support Us</p>
              <p className="text-sm text-gray-600">Make a donation</p>
            </Link>
          </div>
        </div>
      </div>
    </div>
  )
}

export default DashboardPage