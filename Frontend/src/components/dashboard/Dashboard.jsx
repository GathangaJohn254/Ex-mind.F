import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import { useQuery } from 'react-query'
import { moodService } from '../../services/mood'
import { dailyCheckinService } from '../../services/daily-checkin'
import { bookingService } from '../../services/bookings'
import { donationService } from '../../services/donations'
import { formatRelativeTime, formatCurrency } from '../../utils/helpers'
import { 
  Smile, BookOpen, Heart, Calendar, TrendingUp, 
  ChevronRight, Activity, Users, MessageCircle,
  Award, Target, Clock, Sparkles
} from 'lucide-react'
import MoodWidget from './MoodWidget'
import JournalWidget from './JournalWidget'
import DonationWidget from './DonationWidget'
import BookingWidget from './BookingWidget'
import Recommendations from './Recommendations'

const Dashboard = () => {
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

  const { data: bookingData, isLoading: bookingLoading } = useQuery(
    'upcomingBookings',
    () => bookingService.getUserBookings('confirmed'),
    { enabled: !!user }
  )

  const { data: donationStats, isLoading: donationLoading } = useQuery(
    'donationStats',
    () => donationService.getStats(),
    { enabled: !!user }
  )

  const recentMoods = moodData?.history?.slice(0, 5) || []
  const recentCheckins = checkinData?.history?.slice(0, 5) || []
  const upcomingBookings = bookingData?.bookings?.filter(b => new Date(b.scheduled_start) > new Date()) || []
  const nextBooking = upcomingBookings[0]

  const stats = {
    moodCount: moodData?.statistics?.total || 0,
    avgMood: moodData?.statistics?.avg_mood || 0,
    streak: checkinData?.statistics?.current_streak || 0,
    journalCount: moodData?.statistics?.journal_count || 0,
    checkinCount: checkinData?.statistics?.total_checkins || 0,
  }

  const getMoodEmoji = (score) => {
    const emojis = { 1: '😢', 2: '😞', 3: '😕', 4: '😐', 5: '🙂', 6: '😊', 7: '😄', 8: '😃', 9: '🥰', 10: '🤩' }
    return emojis[score] || '😐'
  }

  return (
    <div className="space-y-6">
      {/* Welcome Section */}
      <div className="bg-gradient-to-r from-primary-600 to-secondary-600 rounded-2xl p-6 text-white">
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-2xl font-bold">
              {greeting}, {user?.first_name}! 👋
            </h1>
            <p className="mt-2 text-white/80 max-w-md">
              {stats.streak > 0 
                ? `You're on a ${stats.streak} day streak! Keep going! 🔥`
                : "How are you feeling today? Remember, you're not alone."}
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
          {stats.streak > 0 && (
            <div className="text-center bg-white/10 rounded-xl px-4 py-2">
              <Award className="h-8 w-8 mx-auto mb-1" />
              <p className="text-2xl font-bold">{stats.streak}</p>
              <p className="text-xs">Day Streak</p>
            </div>
          )}
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Avg. Mood</p>
              <p className="text-2xl font-bold text-gray-900">{stats.avgMood || '-'}/10</p>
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
              <p className="text-2xl font-bold text-gray-900">{stats.journalCount}</p>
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
              <p className="text-sm text-gray-500">Check-ins</p>
              <p className="text-2xl font-bold text-gray-900">{stats.checkinCount}</p>
            </div>
            <div className="w-10 h-10 bg-orange-100 rounded-full flex items-center justify-center">
              <Calendar className="h-5 w-5 text-orange-600" />
            </div>
          </div>
          <p className="text-xs text-gray-500 mt-2">total entries</p>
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
          <p className="text-xs text-gray-500 mt-2">in your support network</p>
        </div>
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column - Mood & Journal */}
        <div className="space-y-6">
          <MoodWidget moods={recentMoods} averageMood={stats.avgMood} isLoading={moodLoading} />
          <JournalWidget entries={recentCheckins} isLoading={checkinLoading} />
        </div>

        {/* Middle Column - Next Session & Quick Actions */}
        <div className="space-y-6">
          {/* Next Session Card */}
          <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-semibold text-gray-900">Next Session</h3>
              <Link to="/bookings" className="text-sm text-primary-600 hover:text-primary-700">
                View All
              </Link>
            </div>
            {nextBooking ? (
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-sm font-medium text-gray-900 capitalize">
                    {nextBooking.session_type}
                  </span>
                  <span className="text-xs text-gray-500">{nextBooking.session_mode}</span>
                </div>
                <div className="flex items-center text-sm text-gray-600 mb-2">
                  <Calendar className="h-4 w-4 mr-2" />
                  {new Date(nextBooking.scheduled_start).toLocaleDateString('en-US', { 
                    weekday: 'long', 
                    month: 'long', 
                    day: 'numeric' 
                  })}
                </div>
                <div className="flex items-center text-sm text-gray-600">
                  <Clock className="h-4 w-4 mr-2" />
                  {new Date(nextBooking.scheduled_start).toLocaleTimeString([], { 
                    hour: '2-digit', 
                    minute: '2-digit' 
                  })}
                </div>
                {nextBooking.meeting_link && (
                  <a
                    href={nextBooking.meeting_link}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="mt-3 inline-block w-full text-center px-3 py-2 bg-primary-600 text-white text-sm rounded-lg hover:bg-primary-700 transition-colors"
                  >
                    Join Session
                  </a>
                )}
              </div>
            ) : (
              <div className="text-center py-8">
                <Calendar className="h-12 w-12 text-gray-300 mx-auto mb-3" />
                <p className="text-gray-500">No upcoming sessions</p>
                <Link to="/bookings" className="text-sm text-primary-600 mt-2 inline-block">
                  Book a session
                </Link>
              </div>
            )}
          </div>

          {/* Quick Actions */}
          <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
            <h3 className="font-semibold text-gray-900 mb-4">Quick Actions</h3>
            <div className="grid grid-cols-2 gap-3">
              <Link
                to="/chat"
                className="p-3 bg-primary-50 rounded-lg hover:bg-primary-100 transition-colors text-center"
              >
                <MessageCircle className="h-6 w-6 text-primary-600 mx-auto mb-1" />
                <p className="text-sm font-medium text-gray-900">AI Chat</p>
              </Link>
              <Link
                to="/journal"
                className="p-3 bg-purple-50 rounded-lg hover:bg-purple-100 transition-colors text-center"
              >
                <BookOpen className="h-6 w-6 text-purple-600 mx-auto mb-1" />
                <p className="text-sm font-medium text-gray-900">Journal</p>
              </Link>
              <Link
                to="/therapeutic"
                className="p-3 bg-green-50 rounded-lg hover:bg-green-100 transition-colors text-center"
              >
                <Heart className="h-6 w-6 text-green-600 mx-auto mb-1" />
                <p className="text-sm font-medium text-gray-900">Tools</p>
              </Link>
              <Link
                to="/donations"
                className="p-3 bg-yellow-50 rounded-lg hover:bg-yellow-100 transition-colors text-center"
              >
                <TrendingUp className="h-6 w-6 text-yellow-600 mx-auto mb-1" />
                <p className="text-sm font-medium text-gray-900">Donate</p>
              </Link>
            </div>
          </div>
        </div>

        {/* Right Column - Donations & Recommendations */}
        <div className="space-y-6">
          <DonationWidget stats={donationStats} isLoading={donationLoading} />
          <Recommendations />
        </div>
      </div>

      {/* Recent Activity Feed */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold text-gray-900">Recent Activity</h3>
          <Link to="/activity" className="text-sm text-primary-600 hover:text-primary-700">
            View All
          </Link>
        </div>
        <div className="space-y-3">
          {recentCheckins.slice(0, 3).map((checkin, index) => (
            <div key={index} className="flex items-center justify-between py-2 border-b border-gray-100 last:border-0">
              <div className="flex items-center space-x-3">
                <div className="w-8 h-8 bg-green-100 rounded-full flex items-center justify-center">
                  <Activity className="h-4 w-4 text-green-600" />
                </div>
                <div>
                  <p className="text-sm text-gray-900">Completed daily check-in</p>
                  <p className="text-xs text-gray-500">Mood: {checkin.mood_rating}/10 • Energy: {checkin.energy_level}/10</p>
                </div>
              </div>
              <span className="text-xs text-gray-400">{formatRelativeTime(checkin.checkin_date)}</span>
            </div>
          ))}
          {recentMoods.slice(0, 2).map((mood, index) => (
            <div key={index} className="flex items-center justify-between py-2 border-b border-gray-100">
              <div className="flex items-center space-x-3">
                <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                  <Smile className="h-4 w-4 text-blue-600" />
                </div>
                <div>
                  <p className="text-sm text-gray-900">Logged mood: {mood.overall_mood}/10</p>
                  <p className="text-xs text-gray-500">{getMoodEmoji(mood.overall_mood)} • {mood.notes?.substring(0, 50) || 'No notes'}</p>
                </div>
              </div>
              <span className="text-xs text-gray-400">{formatRelativeTime(mood.created_at)}</span>
            </div>
          ))}
          {recentMoods.length === 0 && recentCheckins.length === 0 && (
            <div className="text-center py-8">
              <Sparkles className="h-12 w-12 text-gray-300 mx-auto mb-3" />
              <p className="text-gray-500">No recent activity</p>
              <Link to="/daily-checkin" className="text-sm text-primary-600 mt-2 inline-block">
                Start your first check-in
              </Link>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default Dashboard