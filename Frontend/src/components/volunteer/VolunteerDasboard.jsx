import React, { useState } from 'react'
import { useQuery } from 'react-query'
import { volunteerService } from '../../services/volunteer'
import { Users, Clock, CheckCircle, AlertTriangle, Phone, Video, MessageCircle, Calendar } from 'lucide-react'
import CrisisAlerts from './CrisisAlerts'
import AppointmentManager from './AppointmentManager'
import HandoffInterface from './HandoffInterface'
import LoadingSpinner from '../common/LoadingSpinner'
import Modal from '../common/Modal'

const VolunteerDashboard = () => {
  const [activeTab, setActiveTab] = useState('alerts')
  const [activeHandoff, setActiveHandoff] = useState(null)

  const { data: dashboard, isLoading } = useQuery(
    'volunteerDashboard',
    () => volunteerService.getDashboard(),
    { refetchInterval: 30000 }
  )

  const { data: sessions } = useQuery(
    'volunteerSessions',
    () => volunteerService.getSessions(),
    { refetchInterval: 30000 }
  )

  const handleAcceptAlert = async (alertId) => {
    try {
      await volunteerService.acceptAlert(alertId)
      // Start handoff
      setActiveHandoff({ alertId })
    } catch (error) {
      console.error('Failed to accept alert:', error)
    }
  }

  const handleResolveAlert = async (alertId) => {
    try {
      await volunteerService.resolveAlert(alertId)
    } catch (error) {
      console.error('Failed to resolve alert:', error)
    }
  }

  const handleConfirmBooking = async (bookingId) => {
    try {
      await volunteerService.confirmBooking(bookingId)
    } catch (error) {
      console.error('Failed to confirm booking:', error)
    }
  }

  const handleCompleteSession = async (bookingId) => {
    try {
      await volunteerService.completeSession(bookingId)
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
      label: 'Completed Sessions',
      value: dashboard?.stats?.total_sessions || 0,
      icon: CheckCircle,
      color: 'text-green-500',
      bg: 'bg-green-50',
    },
    {
      label: 'Response Time',
      value: `${dashboard?.stats?.avg_response_time || 0}s`,
      icon: Clock,
      color: 'text-orange-500',
      bg: 'bg-orange-50',
    },
  ]

  const tabs = [
    { id: 'alerts', label: 'Crisis Alerts', icon: AlertTriangle, count: dashboard?.pending_crises?.length },
    { id: 'appointments', label: 'Appointments', icon: Calendar, count: dashboard?.today_bookings?.length },
    { id: 'sessions', label: 'Past Sessions', icon: CheckCircle },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Volunteer Dashboard</h1>
        <p className="text-gray-600 mt-1">Welcome back, {dashboard?.volunteer?.first_name}</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {stats.map((stat, idx) => (
          <div key={idx} className={`${stat.bg} rounded-xl p-4`}>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">{stat.label}</p>
                <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
              </div>
              <stat.icon className={`h-8 w-8 ${stat.color}`} />
            </div>
          </div>
        ))}
      </div>

      {/* Availability Toggle */}
      <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 flex items-center justify-between">
        <div>
          <h3 className="font-semibold text-gray-900">Availability Status</h3>
          <p className="text-sm text-gray-500">Receive crisis alerts and booking requests</p>
        </div>
        <button className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors">
          I'm Available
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
                <span className="text-sm text-gray-600">⭐ {session.user_rating || 'No rating'}</span>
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

export default VolunteerDashboard