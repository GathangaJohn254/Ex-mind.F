import React, { useState } from 'react'
import { useQuery } from 'react-query'
import { volunteerService } from '../services/volunteer'
import { Users, Clock, CheckCircle, AlertTriangle, Phone, Video, MessageCircle, Calendar, Award, TrendingUp, Heart } from 'lucide-react'
import CrisisAlerts from '../components/volunteer/CrisisAlerts'
import AppointmentManager from '../components/volunteer/AppointmentManager'
import HandoffInterface from '../components/volunteer/HandoffInterface'
import LoadingSpinner from '../components/common/LoadingSpinner'
import Modal from '../components/common/Modal'
import Button from '../components/common/Button'

const VolunteerPage = () => {
  const [activeTab, setActiveTab] = useState('alerts')
  const [activeHandoff, setActiveHandoff] = useState(null)
  const [isAvailable, setIsAvailable] = useState(true)

  const { data: dashboard, isLoading, refetch } = useQuery(
    'volunteerDashboard',
    () => volunteerService.getDashboard(),
    { refetchInterval: 30000 }
  )

  const handleAcceptAlert = async (alertId) => {
    try {
      await volunteerService.acceptAlert(alertId)
      setActiveHandoff({ alertId })
      refetch()
    } catch (error) {
      console.error('Failed to accept alert:', error)
    }
  }

  const handleResolveAlert = async (alertId) => {
    try {
      await volunteerService.resolveAlert(alertId)
      refetch()
    } catch (error) {
      console.error('Failed to resolve alert:', error)
    }
  }

  const handleConfirmBooking = async (bookingId) => {
    try {
      await volunteerService.confirmBooking(bookingId)
      refetch()
    } catch (error) {
      console.error('Failed to confirm booking:', error)
    }
  }

  const handleCompleteSession = async (bookingId) => {
    try {
      await volunteerService.completeSession(bookingId)
      refetch()
    } catch (error) {
      console.error('Failed to complete session:', error)
    }
  }

  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  const stats = [
    {
      label: 'Active Crises',
      value: dashboard?.pending_crises?.length || 0,
      icon: AlertTriangle,
      color: 'text-red-500',
      bg: 'bg-red-50',
    },
    {
      label: 'Today\'s Sessions',
      value: dashboard?.today_bookings?.length || 0,
      icon: Calendar,
      color: 'text-blue-500',
      bg: 'bg-blue-50',
    },
    {
      label: 'Sessions Completed',
      value: dashboard?.stats?.total_sessions || 0,
      icon: CheckCircle,
      color: 'text-green-500',
      bg: 'bg-green-50',
    },
    {
      label: 'Avg Response Time',
      value: `${dashboard?.stats?.avg_response_time || 0}s`,
      icon: Clock,
      color: 'text-orange-500',
      bg: 'bg-orange-50',
    },
    {
      label: 'Crises Handled',
      value: dashboard?.stats?.total_crisis_handled || 0,
      icon: Heart,
      color: 'text-purple-500',
      bg: 'bg-purple-50',
    },
    {
      label: 'Rating',
      value: `${dashboard?.stats?.avg_rating || 0}⭐`,
      icon: Award,
      color: 'text-yellow-500',
      bg: 'bg-yellow-50',
    },
  ]

  const tabs = [
    { id: 'alerts', label: 'Crisis Alerts', icon: AlertTriangle, count: dashboard?.pending_crises?.length },
    { id: 'appointments', label: 'Appointments', icon: Calendar, count: dashboard?.today_bookings?.length },
    { id: 'sessions', label: 'Past Sessions', icon: CheckCircle },
  ]

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Volunteer Dashboard</h1>
          <p className="text-gray-600 mt-1">Welcome back, {dashboard?.volunteer?.first_name}</p>
        </div>
        <Button
          onClick={() => setIsAvailable(!isAvailable)}
          variant={isAvailable ? 'success' : 'outline'}
        >
          {isAvailable ? 'I\'m Available' : 'Set Available'}
        </Button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        {stats.map((stat, idx) => (
          <div key={idx} className={`${stat.bg} rounded-xl p-3`}>
            <div className="flex items-center justify-between">
              <stat.icon className={`h-5 w-5 ${stat.color}`} />
              <span className="text-xl font-bold text-gray-900">{stat.value}</span>
            </div>
            <p className="text-xs text-gray-600 mt-1">{stat.label}</p>
          </div>
        ))}
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <button className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 hover:shadow-md transition-all text-left">
          <Phone className="h-6 w-6 text-primary-600 mb-2" />
          <h3 className="font-semibold text-gray-900">Call Support</h3>
          <p className="text-sm text-gray-500">Connect with users via phone</p>
        </button>
        <button className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 hover:shadow-md transition-all text-left">
          <Video className="h-6 w-6 text-primary-600 mb-2" />
          <h3 className="font-semibold text-gray-900">Video Call</h3>
          <p className="text-sm text-gray-500">Start a video session</p>
        </button>
        <button className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 hover:shadow-md transition-all text-left">
          <MessageCircle className="h-6 w-6 text-primary-600 mb-2" />
          <h3 className="font-semibold text-gray-900">Chat Support</h3>
          <p className="text-sm text-gray-500">Text-based support</p>
        </button>
      </div>

      {/* Tabs */}
      <div className="flex space-x-2 border-b border-gray-200">
        {tabs.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center px-4 py-2 text-sm font-medium transition-colors ${
              activeTab === tab.id
                ? 'text-primary-600 border-b-2 border-primary-600'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            <tab.icon className="h-4 w-4 mr-2" />
            {tab.label}
            {tab.count > 0 && (
              <span className="ml-2 px-2 py-0.5 text-xs bg-red-500 text-white rounded-full">
                {tab.count}
              </span>
            )}
          </button>
        ))}
      </div>

      {/* Content */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        {activeTab === 'alerts' && (
          <CrisisAlerts
            alerts={dashboard?.pending_crises}
            onAccept={handleAcceptAlert}
            onResolve={handleResolveAlert}
          />
        )}
        {activeTab === 'appointments' && (
          <AppointmentManager
            appointments={dashboard?.today_bookings}
            onConfirm={handleConfirmBooking}
            onCancel={handleConfirmBooking}
            onComplete={handleCompleteSession}
          />
        )}
        {activeTab === 'sessions' && (
          <div className="space-y-3">
            {dashboard?.recent_sessions?.map(session => (
              <div key={session.booking_id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium text-gray-900 capitalize">{session.session_type} Session</p>
                  <p className="text-sm text-gray-500">{new Date(session.scheduled_start).toLocaleString()}</p>
                </div>
                <div className="flex items-center space-x-2">
                  {session.user_rating && (
                    <span className="text-sm text-yellow-500">⭐ {session.user_rating}</span>
                  )}
                  <span className="text-sm text-gray-600">{session.duration_minutes} min</span>
                </div>
              </div>
            ))}
            {dashboard?.recent_sessions?.length === 0 && (
              <p className="text-center text-gray-500 py-8">No past sessions yet</p>
            )}
          </div>
        )}
      </div>

      {/* Handoff Modal */}
      <Modal
        isOpen={!!activeHandoff}
        onClose={() => setActiveHandoff(null)}
        title="Active Support Session"
        size="lg"
      >
        {activeHandoff && (
          <HandoffInterface
            conversation={activeHandoff.conversation}
            user={activeHandoff.user}
            onComplete={() => setActiveHandoff(null)}
          />
        )}
      </Modal>
    </div>
  )
}

export default VolunteerPage