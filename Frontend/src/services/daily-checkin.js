import api from './api'

export const dailyCheckinService = {
  createCheckin: async (data) => {
    const response = await api.post('/daily-checkin', data)
    return response.data.data
  },

  getCheckin: async (date = null) => {
    const params = date ? { date } : {}
    const response = await api.get('/daily-checkin', { params })
    return response.data.data
  },

  getCheckinHistory: async (days = 30) => {
    const response = await api.get('/daily-checkin/history', { params: { days } })
    return response.data
  },

  getWeeklySummary: async () => {
    const response = await api.get('/daily-checkin/weekly-summary')
    return response.data.data
  },

  sendReminder: async () => {
    const response = await api.post('/daily-checkin/reminder')
    return response.data
  },
}