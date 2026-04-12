import api from './api'

export const donationService = {
  createDonation: async (data) => {
    const response = await api.post('/donations', data)
    return response.data.data
  },

  getDonations: async (page = 1, perPage = 20, status = null) => {
    const params = { page, per_page: perPage }
    if (status) params.status = status
    const response = await api.get('/donations', { params })
    return response.data
  },

  getDonation: async (donationId) => {
    const response = await api.get(`/donations/${donationId}`)
    return response.data.data
  },

  getReceipt: async (donationId) => {
    const response = await api.get(`/donations/${donationId}/receipt`, {
      responseType: 'blob',
    })
    return response.data
  },

  getStats: async () => {
    const response = await api.get('/donations/stats')
    return response.data.data
  },

  getLeaderboard: async (limit = 20, timeframe = 'month') => {
    const response = await api.get('/donations/leaderboard', {
      params: { limit, timeframe },
    })
    return response.data.data
  },

  exportDonations: async (format = 'csv', startDate = null, endDate = null) => {
    const params = { format }
    if (startDate) params.start_date = startDate
    if (endDate) params.end_date = endDate
    const response = await api.get('/donations/export', {
      params,
      responseType: 'blob',
    })
    return response.data
  },
}