import api from './api'

export const bookingService = {
  createBooking: async (data) => {
    const response = await api.post('/bookings', data)
    return response.data.data
  },

  confirmBooking: async (bookingId) => {
    const response = await api.post(`/bookings/${bookingId}/confirm`)
    return response.data.data
  },

  cancelBooking: async (bookingId, reason = null) => {
    const response = await api.post(`/bookings/${bookingId}/cancel`, { reason })
    return response.data
  },

  rescheduleBooking: async (bookingId, newStart, durationMinutes = null) => {
    const response = await api.post(`/bookings/${bookingId}/reschedule`, {
      new_start: newStart,
      duration_minutes: durationMinutes,
    })
    return response.data.data
  },

  getUserBookings: async (status = null, page = 1, perPage = 20) => {
    const params = { page, per_page: perPage }
    if (status) params.status = status
    const response = await api.get('/bookings/user', { params })
    return response.data
  },

  getVolunteerBookings: async (status = null, page = 1, perPage = 20) => {
    const params = { page, per_page: perPage }
    if (status) params.status = status
    const response = await api.get('/bookings/volunteer', { params })
    return response.data
  },

  getAvailableSlots: async (volunteerId, date, duration = 30) => {
    const response = await api.get(`/bookings/available-slots/${volunteerId}`, {
      params: { date, duration },
    })
    return response.data.data
  },

  addFeedback: async (bookingId, rating, feedback) => {
    const response = await api.post(`/bookings/${bookingId}/feedback`, { rating, feedback })
    return response.data
  },
}