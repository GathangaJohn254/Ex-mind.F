import api from './api'

export const learnGrowService = {
  getResources: async (params = {}) => {
    const response = await api.get('/learn-grow/resources', { params })
    return response.data
  },

  getResource: async (resourceId) => {
    const response = await api.get(`/learn-grow/resources/${resourceId}`)
    return response.data.data
  },

  trackProgress: async (resourceId, progressPercent, position = null, timeSpent = null) => {
    const response = await api.post(`/learn-grow/resources/${resourceId}/progress`, {
      progress_percent: progressPercent,
      position,
      time_spent: timeSpent,
    })
    return response.data
  },

  markCompleted: async (resourceId, rating = null, feedback = null) => {
    const response = await api.post(`/learn-grow/resources/${resourceId}/complete`, {
      rating,
      feedback,
    })
    return response.data
  },

  getUserProgress: async () => {
    const response = await api.get('/learn-grow/progress')
    return response.data
  },

  getRecommendations: async (limit = 5) => {
    const response = await api.get('/learn-grow/recommendations', { params: { limit } })
    return response.data.data
  },

  searchResources: async (query, page = 1, perPage = 20) => {
    const response = await api.get('/learn-grow/search', {
      params: { q: query, page, per_page: perPage },
    })
    return response.data
  },
}