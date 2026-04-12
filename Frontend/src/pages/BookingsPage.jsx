import React, { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { bookingService } from '../services/bookings'
import { SESSION_TYPES, SESSION_MODES } from '../utils/constants'
import { formatDateTime, formatRelativeTime } from '../utils/helpers'
import { toast } from 'react-hot-toast'
import { Calendar, Clock, Video, Phone, MessageCircle, MapPin, X, Check, AlertCircle } from 'lucide-react'
import CalendarView from 'react-calendar'
import 'react-calendar/dist/Calendar.css'

const BookingsPage = () => {
  const { user } = useAuth()
  const queryClient = useQueryClient()
  const [selectedDate, setSelectedDate] = useState(new Date())
  const [showBookingForm, setShowBookingForm] = useState(false)
  const [formData, setFormData] = useState({
    volunteer_id: null,
    scheduled_start: '',
    duration_minutes: 30,
    session_type: 'initial',
    session_mode: 'voice',
    topics: [],
  })

  const { data: bookings, isLoading: bookingsLoading } = useQuery(
    ['userBookings'],
    () => bookingService.getUserBookings(),
    { enabled: !!user }
  )

  const { data: availableSlots, isLoading: slotsLoading } = useQuery(
    ['availableSlots', selectedDate],
    () => bookingService.getAvailableSlots(selectedDate.toISOString().split('T')[0]),
    { enabled: showBookingForm }
  )

  const createMutation = useMutation(
    (data) => bookingService.createBooking(data),
    {
      onSuccess: () => {
        queryClient.invalidateQueries(['userBookings'])
        toast.success('Booking request sent!')
        setShowBookingForm(false)
        resetForm()
      },
      onError: (error) => {
        toast.error(error.response?.data?.message || 'Failed to create booking')
      }
    }
  )

  const cancelMutation = useMutation(
    (id) => bookingService.cancelBooking(id),
    {
      onSuccess: () => {
        queryClient.invalidateQueries(['userBookings'])
        toast.success('Booking cancelled')
      },
      onError: () => toast.error('Failed to cancel booking')
    }
  )

  const resetForm = () => {
    setFormData({
      volunteer_id: null,
      scheduled_start: '',
      duration_minutes: 30,
      session_type: 'initial',
      session_mode: 'voice',
      topics: [],
    })
  }

  const handleSlotSelect = (slot) => {
    setFormData({ ...formData, scheduled_start: slot.start })
  }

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
      case 'confirmed': return 'text-green-600 bg-green-50'
      case 'pending': return 'text-yellow-600 bg-yellow-50'
      case 'completed': return 'text-blue-600 bg-blue-50'
      case 'cancelled': return 'text-red-600 bg-red-50'
      default: return 'text-gray-600 bg-gray-50'
    }
  }

  const upcomingBookings = bookings?.bookings?.filter(b => 
    new Date(b.scheduled_start) > new Date() && b.status !== 'cancelled'
  ) || []
  
  const pastBookings = bookings?.bookings?.filter(b => 
    new Date(b.scheduled_start) <= new Date() || b.status === 'cancelled'
  ) || []

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Bookings</h1>
          <p className="text-gray-600 mt-1">Schedule sessions with our trained volunteers</p>
        </div>
        <button
          onClick={() => setShowBookingForm(true)}
          className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
        >
          Book a Session
        </button>
      </div>

      {/* Upcoming Sessions */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Upcoming Sessions</h2>
        {bookingsLoading ? (
          <div className="flex justify-center py-8">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>
        ) : upcomingBookings.length === 0 ? (
          <p className="text-center text-gray-500 py-8">No upcoming sessions</p>
        ) : (
          <div className="space-y-4">
            {upcomingBookings.map(booking => (
              <div key={booking.booking_id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                <div className="flex items-center space-x-4">
                  <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center">
                    {getSessionIcon(booking.session_mode)}
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">{SESSION_TYPES.find(t => t.value === booking.session_type)?.label || booking.session_type}</p>
                    <div className="flex items-center space-x-3 mt-1">
                      <span className="text-sm text-gray-500 flex items-center">
                        <Calendar className="h-3 w-3 mr-1" />
                        {formatDateTime(booking.scheduled_start, 'MMM dd, yyyy')}
                      </span>
                      <span className="text-sm text-gray-500 flex items-center">
                        <Clock className="h-3 w-3 mr-1" />
                        {formatDateTime(booking.scheduled_start, 'HH:mm')}
                      </span>
                      <span className={`text-xs px-2 py-0.5 rounded-full capitalize ${getStatusColor(booking.status)}`}>
                        {booking.status}
                      </span>
                    </div>
                  </div>
                </div>
                {booking.status === 'pending' && (
                  <button
                    onClick={() => {
                      if (confirm('Are you sure you want to cancel this booking?')) {
                        cancelMutation.mutate(booking.booking_id)
                      }
                    }}
                    className="p-2 text-gray-400 hover:text-red-600 transition-colors"
                  >
                    <X className="h-5 w-5" />
                  </button>
                )}
                {booking.status === 'confirmed' && booking.meeting_link && (
                  <a
                    href={booking.meeting_link}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="px-3 py-1 bg-primary-600 text-white text-sm rounded-lg hover:bg-primary-700 transition-colors"
                  >
                    Join Session
                  </a>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Past Sessions */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Past Sessions</h2>
        {pastBookings.length === 0 ? (
          <p className="text-center text-gray-500 py-8">No past sessions</p>
        ) : (
          <div className="space-y-4">
            {pastBookings.slice(0, 5).map(booking => (
              <div key={booking.booking_id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg opacity-75">
                <div className="flex items-center space-x-4">
                  <div className="w-12 h-12 bg-gray-200 rounded-full flex items-center justify-center">
                    {getSessionIcon(booking.session_mode)}
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">{SESSION_TYPES.find(t => t.value === booking.session_type)?.label || booking.session_type}</p>
                    <div className="flex items-center space-x-3 mt-1">
                      <span className="text-sm text-gray-500 flex items-center">
                        <Calendar className="h-3 w-3 mr-1" />
                        {formatDateTime(booking.scheduled_start, 'MMM dd, yyyy')}
                      </span>
                      <span className="text-sm text-gray-500 flex items-center">
                        <Clock className="h-3 w-3 mr-1" />
                        {formatDateTime(booking.scheduled_start, 'HH:mm')}
                      </span>
                      <span className={`text-xs px-2 py-0.5 rounded-full capitalize ${getStatusColor(booking.status)}`}>
                        {booking.status}
                      </span>
                    </div>
                  </div>
                </div>
                {booking.user_rating && (
                  <div className="text-sm text-yellow-500">⭐ {booking.user_rating}/5</div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Booking Modal */}
      {showBookingForm && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <div className="sticky top-0 bg-white border-b border-gray-100 p-4 flex items-center justify-between">
              <h2 className="text-xl font-bold text-gray-900">Book a Session</h2>
              <button
                onClick={() => setShowBookingForm(false)}
                className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="p-6 space-y-6">
              {/* Session Type */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Session Type</label>
                <div className="grid grid-cols-2 gap-2">
                  {SESSION_TYPES.map(type => (
                    <button
                      key={type.value}
                      type="button"
                      onClick={() => setFormData({ ...formData, session_type: type.value })}
                      className={`p-3 rounded-lg border text-left transition-colors ${
                        formData.session_type === type.value
                          ? 'border-primary-600 bg-primary-50 text-primary-700'
                          : 'border-gray-200 hover:border-primary-300'
                      }`}
                    >
                      <p className="font-medium">{type.label}</p>
                    </button>
                  ))}
                </div>
              </div>

              {/* Session Mode */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Session Mode</label>
                <div className="grid grid-cols-4 gap-2">
                  {SESSION_MODES.map(mode => (
                    <button
                      key={mode.value}
                      type="button"
                      onClick={() => setFormData({ ...formData, session_mode: mode.value })}
                      className={`p-3 rounded-lg border text-center transition-colors ${
                        formData.session_mode === mode.value
                          ? 'border-primary-600 bg-primary-50 text-primary-700'
                          : 'border-gray-200 hover:border-primary-300'
                      }`}
                    >
                      {mode.icon === 'Video' && <Video className="h-5 w-5 mx-auto mb-1" />}
                      {mode.icon === 'Phone' && <Phone className="h-5 w-5 mx-auto mb-1" />}
                      {mode.icon === 'MessageCircle' && <MessageCircle className="h-5 w-5 mx-auto mb-1" />}
                      {mode.icon === 'MapPin' && <MapPin className="h-5 w-5 mx-auto mb-1" />}
                      <p className="text-sm">{mode.label}</p>
                    </button>
                  ))}
                </div>
              </div>

              {/* Duration */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Duration</label>
                <div className="flex space-x-2">
                  {[30, 45, 60].map(duration => (
                    <button
                      key={duration}
                      type="button"
                      onClick={() => setFormData({ ...formData, duration_minutes: duration })}
                      className={`px-4 py-2 rounded-lg border transition-colors ${
                        formData.duration_minutes === duration
                          ? 'border-primary-600 bg-primary-50 text-primary-700'
                          : 'border-gray-200 hover:border-primary-300'
                      }`}
                    >
                      {duration} min
                    </button>
                  ))}
                </div>
              </div>

              {/* Calendar and Slots */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Select Date</label>
                <CalendarView
                  onChange={setSelectedDate}
                  value={selectedDate}
                  minDate={new Date()}
                  className="w-full border rounded-lg"
                />
              </div>

              {slotsLoading ? (
                <div className="flex justify-center py-8">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
                </div>
              ) : availableSlots?.length > 0 ? (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Available Times</label>
                  <div className="grid grid-cols-3 gap-2">
                    {availableSlots.map((slot, idx) => (
                      <button
                        key={idx}
                        type="button"
                        onClick={() => handleSlotSelect(slot)}
                        className={`p-2 rounded-lg border text-center transition-colors ${
                          formData.scheduled_start === slot.start
                            ? 'border-primary-600 bg-primary-50 text-primary-700'
                            : 'border-gray-200 hover:border-primary-300'
                        }`}
                      >
                        {new Date(slot.start).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="bg-yellow-50 rounded-lg p-4 flex items-center space-x-3">
                  <AlertCircle className="h-5 w-5 text-yellow-600" />
                  <p className="text-sm text-yellow-800">No available slots for this date. Please select another date.</p>
                </div>
              )}

              {/* Topics */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Topics to Discuss (Optional)</label>
                <input
                  type="text"
                  placeholder="Separate topics with commas"
                  value={formData.topics.join(', ')}
                  onChange={(e) => setFormData({ ...formData, topics: e.target.value.split(',').map(t => t.trim()).filter(t => t) })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                />
              </div>

              <div className="flex justify-end space-x-3 pt-4 border-t border-gray-100">
                <button
                  onClick={() => setShowBookingForm(false)}
                  className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
                >
                  Cancel
                </button>
                <button
                  onClick={() => {
                    if (!formData.scheduled_start) {
                      toast.error('Please select a time slot')
                      return
                    }
                    createMutation.mutate(formData)
                  }}
                  disabled={createMutation.isLoading}
                  className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors disabled:opacity-50"
                >
                  {createMutation.isLoading ? 'Booking...' : 'Confirm Booking'}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default BookingsPage