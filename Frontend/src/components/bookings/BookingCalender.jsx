import React, { useState } from 'react'
import Calendar from 'react-calendar'
import 'react-calendar/dist/Calendar.css'
import { format } from 'date-fns'

const BookingCalendar = ({ onDateSelect, availableDates = [], selectedDate }) => {
  const [date, setDate] = useState(selectedDate || new Date())

  const handleDateChange = (newDate) => {
    setDate(newDate)
    onDateSelect?.(newDate)
  }

  const tileClassName = ({ date, view }) => {
    if (view !== 'month') return null
    
    const dateStr = format(date, 'yyyy-MM-dd')
    if (availableDates.includes(dateStr)) {
      return 'bg-primary-100 text-primary-700 rounded-full'
    }
    return null
  }

  const tileDisabled = ({ date, view }) => {
    if (view !== 'month') return false
    // Disable past dates
    return date < new Date().setHours(0, 0, 0, 0)
  }

  return (
    <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
      <h3 className="font-semibold text-gray-900 mb-4">Select Date</h3>
      <Calendar
        onChange={handleDateChange}
        value={date}
        tileClassName={tileClassName}
        tileDisabled={tileDisabled}
        minDate={new Date()}
        className="w-full border-0"
      />
      <div className="mt-4 flex items-center justify-center space-x-4 text-xs text-gray-500">
        <div className="flex items-center">
          <div className="w-3 h-3 bg-primary-100 rounded-full mr-1"></div>
          <span>Available</span>
        </div>
        <div className="flex items-center">
          <div className="w-3 h-3 bg-gray-200 rounded-full mr-1"></div>
          <span>Unavailable</span>
        </div>
      </div>
    </div>
  )
}

export default BookingCalendar