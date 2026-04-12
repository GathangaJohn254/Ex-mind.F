import React, { useState } from 'react'
import { useBookings } from '../../hooks/useBookings'
import { Calendar, Clock, Filter, Plus } from 'lucide-react'
import BookingCalendar from './BookingCalendar'
import BookingForm from './BookingForm'
import BookingList from './BookingList'
import SessionDetails from './SessionDetails'
import Modal from '../common/Modal'
import Button from '../common/Button'

const BookingsPage = () => {
  const [showBookingModal, setShowBookingModal] = useState(false)
  const [selectedSession, setSelectedSession] = useState(null)
  const [selectedDate, setSelectedDate] = useState(new Date())
  const [filter, setFilter] = useState('upcoming')
  const { 
    userBookings, 
    upcomingBookings, 
    isLoading, 
    createBooking, 
    isCreating,
    cancelBooking,
    getAvailableSlots 
  } = useBookings()
  const [availableSlots, setAvailableSlots] = useState([])

  const handleDateSelect = async (date) => {
    setSelectedDate(date)
    // Fetch available slots for selected date (would need volunteer_id)
    const slots = await getAvailableSlots(1, date) // placeholder volunteer_id
    setAvailableSlots(slots)
  }

  const handleCreateBooking = async (data) => {
    await createBooking(data)
    setShowBookingModal(false)
  }

  const filteredBookings = filter === 'upcoming' ? upcomingBookings : userBookings

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Bookings</h1>
          <p className="text-gray-600 mt-1">Schedule and manage your sessions</p>
        </div>
        <Button onClick={() => setShowBookingModal(true)}>
          <Plus className="h-4 w-4 mr-2" />
          New Booking
        </Button>
      </div>

      {/* Filter Tabs */}
      <div className="flex space-x-2 border-b border-gray-200">
        <button
          onClick={() => setFilter('upcoming')}
          className={`px-4 py-2 text-sm font-medium transition-colors ${
            filter === 'upcoming'
              ? 'text-primary-600 border-b-2 border-primary-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          Upcoming
        </button>
        <button
          onClick={() => setFilter('all')}
          className={`px-4 py-2 text-sm font-medium transition-colors ${
            filter === 'all'
              ? 'text-primary-600 border-b-2 border-primary-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          All Bookings
        </button>
      </div>

      {/* Booking List */}
      <BookingList
        bookings={filteredBookings}
        onSelect={setSelectedSession}
        onCancel={cancelBooking}
        type={filter}
      />

      {/* Session Details Modal */}
      <Modal
        isOpen={!!selectedSession}
        onClose={() => setSelectedSession(null)}
        title="Session Details"
      >
        {selectedSession && (
          <SessionDetails
            session={selectedSession}
            onClose={() => setSelectedSession(null)}
            onCancel={cancelBooking}
          />
        )}
      </Modal>

      {/* New Booking Modal */}
      <Modal
        isOpen={showBookingModal}
        onClose={() => setShowBookingModal(false)}
        title="Book a Session"
        size="lg"
      >
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <BookingCalendar
            onDateSelect={handleDateSelect}
            selectedDate={selectedDate}
          />
          <BookingForm
            onSubmit={handleCreateBooking}
            isSubmitting={isCreating}
            availableSlots={availableSlots}
          />
        </div>
      </Modal>
    </div>
  )
}

export default BookingsPage