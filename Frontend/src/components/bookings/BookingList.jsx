import React from 'react'
import { Calendar, Clock, Video, Phone, MessageCircle, MapPin, ChevronRight } from 'lucide-react'
import { formatDateTime } from '../../utils/helpers'

const BookingList = ({ bookings, onSelect, onCancel, type = 'upcoming' }) => {
  const getSessionIcon = (mode) => {
    switch(mode) {
      case 'video': return <Video className="h-4 w-4" />
      case 'voice': return <Phone className="h-4 w-4" />
      case 'chat': return <MessageCircle className="h-4 w-4" />
      case 'in_person': return <MapPin className="h-4 w-4" />
      default: return <Calendar className="h-4 w-4" />
    }
  }

  const getStatusColor = (status) => {
    switch(status) {
      case 'confirmed': return 'bg-green-100 text-green-800'
      case 'pending': return 'bg-yellow-100 text-yellow-800'
      case 'completed': return 'bg-blue-100 text-blue-800'
      case 'cancelled': return 'bg-red-100 text-red-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  if (bookings.length === 0) {
    return (
      <div className="text-center py-12">
        <Calendar className="h-12 w-12 text-gray-300 mx-auto mb-3" />
        <p className="text-gray-500">No {type} bookings</p>
      </div>
    )
  }

  return (
    <div className="space-y-3">
      {bookings.map((booking) => (
        <div
          key={booking.booking_id}
          className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 hover:shadow-md transition-shadow cursor-pointer"
          onClick={() => onSelect?.(booking)}
        >
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <div className="flex items-center space-x-3 mb-2">
                <span className="capitalize font-medium text-gray-900">
                  {booking.session_type} Session
                </span>
                <span className={`px-2 py-0.5 text-xs rounded-full ${getStatusColor(booking.status)}`}>
                  {booking.status}
                </span>
              </div>
              <div className="flex items-center space-x-4 text-sm text-gray-600 mb-2">
                <div className="flex items-center">
                  <Calendar className="h-3 w-3 mr-1" />
                  {formatDateTime(booking.scheduled_start, 'MMM dd, yyyy')}
                </div>
                <div className="flex items-center">
                  <Clock className="h-3 w-3 mr-1" />
                  {formatDateTime(booking.scheduled_start, 'HH:mm')}
                </div>
                <div className="flex items-center">
                  {getSessionIcon(booking.session_mode)}
                  <span className="ml-1 capitalize">{booking.session_mode}</span>
                </div>
              </div>
              {booking.topics?.length > 0 && (
                <div className="flex flex-wrap gap-1">
                  {booking.topics.slice(0, 3).map((topic, idx) => (
                    <span key={idx} className="px-2 py-0.5 bg-gray-100 text-gray-600 text-xs rounded-full">
                      {topic}
                    </span>
                  ))}
                  {booking.topics.length > 3 && (
                    <span className="text-xs text-gray-400">+{booking.topics.length - 3}</span>
                  )}
                </div>
              )}
            </div>
            <div className="flex items-center space-x-2">
              {booking.status === 'pending' && (
                <button
                  onClick={(e) => {
                    e.stopPropagation()
                    onCancel?.(booking.booking_id)
                  }}
                  className="px-3 py-1 text-sm text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                >
                  Cancel
                </button>
              )}
              {booking.status === 'confirmed' && booking.meeting_link && (
                <a
                  href={booking.meeting_link}
                  target="_blank"
                  rel="noopener noreferrer"
                  onClick={(e) => e.stopPropagation()}
                  className="px-3 py-1 text-sm bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
                >
                  Join
                </a>
              )}
              <ChevronRight className="h-5 w-5 text-gray-400" />
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}

export default BookingList