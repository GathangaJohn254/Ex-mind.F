import api from './api'

export const moodService = {
  createMood: async (data) => {
    const response = await api.post('/mood', data)
    return response.data.data
  },

  updateMood: async (moodId, data) => {
    const response = await api.put(`/mood/${moodId}`, data)
    return response.data.data
  },

  getMood: async (moodId) => {
    const response = await api.get(`/mood/${moodId}`)
    return response.data.data
  },

  getMoodByDate: async (date) => {
    const response = await api.get('/mood', { params: { date } })
    return response.data.data
  },

  getMoodHistory: async (days = 30, page = 1, perPage = 20) => {
    const response = await api.get('/mood/history', {
      params: { days, page, per_page: perPage },
    })
    return response.data
  },

  getMoodTrends: async (days = 30) => {
    const response = await api.get('/mood/trends', { params: { days } })
    return response.data.data
  },

  deleteMood: async (moodId) => {
    const response = await api.delete(`/mood/${moodId}`)
    return response.data
  },
}