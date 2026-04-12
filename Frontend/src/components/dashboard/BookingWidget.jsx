import React from 'react'
import { Link } from 'react-router-dom'
import { Calendar, Clock, Video, Phone, MessageCircle } from 'lucide-react'
import { formatDateTime } from '../../utils/helpers'

const BookingWidget = ({ bookings, isLoading }) => {
  if (isLoading) {
    return (
      <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
        <div className="animate-pulse">
          <div className="h-4 bg-gray-200 rounded w-1/3 mb-4"></div>
          <div className="space-y-3">
            <div className="h-16 bg-gray-200 rounded"></div>
          </div>
        </div>
      </div>
    )
  }

  const upcomingBookings = bookings?.filter(b => new Date(b.scheduled_start) > new Date()) || []
  const nextBooking = upcomingBookings[0]

  const getModeIcon = (mode) => {
    switch(mode) {
      case 'video': return <Video className="h-4 w-4" />
      case 'voice': return <Phone className="h-4 w-4" />
      case 'chat': return <MessageCircle className="h-4 w-4" />
      default: return <Calendar className="h-4 w-4" />
    }
  }

  return (
    <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-2">
          <Calendar className="h-5 w-5 text-primary-600" />
          <h3 className="font-semibold text-gray-900">Upcoming Sessions</h3>
        </div>
        <Link to="/bookings" className="text-sm text-primary-600 hover:text-primary-700">
          Book Now
        </Link>
      </div>

      {nextBooking ? (
        <div className="bg-gray-50 rounded-lg p-3">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-gray-900 capitalize">
              {nextBooking.session_type}
            </span>
            <span className="flex items-center text-xs text-gray-500">
              {getModeIcon(nextBooking.session_mode)}
              <span className="ml-1">{nextBooking.session_mode}</span>
            </span>
          </div>
          <div className="flex items-center text-sm text-gray-600">
            <Clock className="h-3 w-3 mr-1" />
            {formatDateTime(nextBooking.scheduled_start, 'MMM dd, HH:mm')}
          </div>
          {nextBooking.meeting_link && (
            <a
              href={nextBooking.meeting_link}
              target="_blank"
              rel="noopener noreferrer"
              className="mt-2 inline-block text-xs text-primary-600 hover:text-primary-700"
            >
              Join Session →
            </a>
          )}
        </div>
      ) : (
        <div className="text-center py-6">
          <p className="text-gray-500">No upcoming sessions</p>
          <Link to="/bookings" className="text-sm text-primary-600 mt-2 inline-block">
            Book a session
          </Link>
        </div>
      )}

      {upcomingBookings.length > 1 && (
        <div className="mt-3 pt-3 border-t border-gray-100">
          <p className="text-xs text-gray-500">
            +{upcomingBookings.length - 1} more upcoming session{upcomingBookings.length - 1 !== 1 ? 's' : ''}
          </p>
        </div>
      )}
    </div>
  )
}

export default BookingWidget