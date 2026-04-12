import React, { useState } from 'react'
import { Calendar, Clock, Video, Phone, MessageCircle, MapPin, Check, X, AlertCircle } from 'lucide-react'
import { formatDateTime } from '../../utils/helpers'
import Button from '../common/Button'

const AppointmentManager = ({ appointments, onConfirm, onCancel, onComplete }) => {
  const [selectedAppointment, setSelectedAppointment] = useState(null)
  const [filter, setFilter] = useState('upcoming')

  const filteredAppointments = appointments?.filter(apt => {
    if (filter === 'upcoming') return new Date(apt.scheduled_start) > new Date() && apt.status !== 'cancelled'
    if (filter === 'pending') return apt.status === 'pending'
    if (filter === 'completed') return apt.status === 'completed'
    if (filter === 'cancelled') return apt.status === 'cancelled'
    return true
  }) || []

  const getSessionIcon = (mode) => {
    switch(mode) {
      case 'video': return <Video className="h-4 w-4" />
      case 'voice': return <Phone className="h-4 w-4" />
      case 'chat': return <MessageCircle className="h-4 w-4" />
      case 'in_person': return <MapPin className="h-4 w-4" />
      default: return <Calendar className="h-4 w-4" />
    }
  }

  const getStatusBadge = (status) => {
    switch(status) {
      case 'confirmed':
        return <span className="px-2 py-0.5 text-xs rounded-full bg-green-100 text-green-800">Confirmed</span>
      case 'pending':
        return <span className="px-2 py-0.5 text-xs rounded-full bg-yellow-100 text-yellow-800">Pending</span>
      case 'completed':
        return <span className="px-2 py-0.5 text-xs rounded-full bg-blue-100 text-blue-800">Completed</span>
      case 'cancelled':
        return <span className="px-2 py-0.5 text-xs rounded-full bg-red-100 text-red-800">Cancelled</span>
      default:
        return <span className="px-2 py-0.5 text-xs rounded-full bg-gray-100 text-gray-800">{status}</span>
    }
  }

  return (
    <div className="space-y-4">
      {/* Filters */}
      <div className="flex space-x-2 border-b border-gray-200 pb-2">
        {['upcoming', 'pending', 'completed', 'cancelled'].map(f => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`px-3 py-1 text-sm rounded-lg capitalize transition-colors ${
              filter === f
                ? 'bg-primary-100 text-primary-700'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            {f}
          </button>
        ))}
      </div>

      {/* Appointments List */}
      <div className="space-y-3">
        {filteredAppointments.map(apt => (
          <div
            key={apt.booking_id}
            className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 hover:shadow-md transition-all"
          >
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center space-x-3 mb-2">
                  <h4 className="font-semibold text-gray-900 capitalize">{apt.session_type} Session</h4>
                  {getStatusBadge(apt.status)}
                </div>
                <div className="flex items-center space-x-4 text-sm text-gray-600 mb-2">
                  <div className="flex items-center">
                    <Calendar className="h-3 w-3 mr-1" />
                    {formatDateTime(apt.scheduled_start, 'MMM dd, yyyy')}
                  </div>
                  <div className="flex items-center">
                    <Clock className="h-3 w-3 mr-1" />
                    {formatDateTime(apt.scheduled_start, 'HH:mm')}
                  </div>
                  <div className="flex items-center">
                    {getSessionIcon(apt.session_mode)}
                    <span className="ml-1 capitalize">{apt.session_mode}</span>
                  </div>
                </div>
                <p className="text-sm text-gray-600">User: <span className="font-medium">{apt.user?.full_name || 'User'}</span></p>
                {apt.topics?.length > 0 && (
                  <div className="flex flex-wrap gap-1 mt-2">
                    {apt.topics.map((topic, idx) => (
                      <span key={idx} className="px-2 py-0.5 bg-gray-100 text-gray-600 text-xs rounded-full">
                        {topic}
                      </span>
                    ))}
                  </div>
                )}
              </div>
              <div className="flex space-x-2">
                {apt.status === 'pending' && (
                  <>
                    <button
                      onClick={() => onConfirm?.(apt.booking_id)}
                      className="p-2 text-green-600 hover:bg-green-50 rounded-lg"
                      title="Confirm"
                    >
                      <Check className="h-4 w-4" />
                    </button>
                    <button
                      onClick={() => onCancel?.(apt.booking_id)}
                      className="p-2 text-red-600 hover:bg-red-50 rounded-lg"
                      title="Cancel"
                    >
                      <X className="h-4 w-4" />
                    </button>
                  </>
                )}
                {apt.status === 'confirmed' && (
                  <>
                    {apt.meeting_link && (
                      <a
                        href={apt.meeting_link}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="px-3 py-1 bg-primary-600 text-white text-sm rounded-lg hover:bg-primary-700"
                      >
                        Join
                      </a>
                    )}
                    <button
                      onClick={() => onComplete?.(apt.booking_id)}
                      className="px-3 py-1 bg-green-600 text-white text-sm rounded-lg hover:bg-green-700"
                    >
                      Complete
                    </button>
                  </>
                )}
              </div>
            </div>
          </div>
        ))}

        {filteredAppointments.length === 0 && (
          <div className="text-center py-12 bg-gray-50 rounded-xl">
            <Calendar className="h-12 w-12 text-gray-300 mx-auto mb-3" />
            <p className="text-gray-500">No {filter} appointments</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default AppointmentManager