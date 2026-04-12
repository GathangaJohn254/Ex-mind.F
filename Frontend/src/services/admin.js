import api from './api'

export const adminService = {
  getDashboardStats: async () => {
    const response = await api.get('/admin/dashboard/stats')
    return response.data.data
  },

  getRecentActivity: async (limit = 50) => {
    const response = await api.get('/admin/activity', { params: { limit } })
    return response.data.data
  },

  getUserAnalytics: async (startDate = null, endDate = null) => {
    const params = {}
    if (startDate) params.start_date = startDate
    if (endDate) params.end_date = endDate
    const response = await api.get('/admin/analytics/users', { params })
    return response.data.data
  },

  getDonationAnalytics: async (startDate = null, endDate = null) => {
    const params = {}
    if (startDate) params.start_date = startDate
    if (endDate) params.end_date = endDate
    const response = await api.get('/admin/analytics/donations', { params })
    return response.data.data
  },

  getCrisisAnalytics: async (startDate = null, endDate = null) => {
    const params = {}
    if (startDate) params.start_date = startDate
    if (endDate) params.end_date = endDate
    const response = await api.get('/admin/analytics/crisis', { params })
    return response.data.data
  },

  getSystemHealth: async () => {
    const response = await api.get('/admin/health')
    return response.data.data
  },

  getUsers: async (page = 1, perPage = 20, role = null, activeOnly = true) => {
    const params = { page, per_page: perPage, active_only: activeOnly }
    if (role) params.role = role
    const response = await api.get('/admin/users', { params })
    return response.data
  },

  searchUsers: async (query, page = 1, perPage = 20) => {
    const response = await api.get('/admin/users/search', {
      params: { q: query, page, per_page: perPage },
    })
    return response.data
  },

  manageUser: async (userId, action, data = {}) => {
    const response = await api.post(`/admin/users/${userId}/manage`, { action, ...data })
    return response.data
  },

  exportData: async (type = 'all', startDate = null, endDate = null, format = 'json') => {
    const params = { type, format }
    if (startDate) params.start_date = startDate
    if (endDate) params.end_date = endDate
    const response = await api.get('/admin/export', {
      params,
      responseType: format === 'csv' ? 'blob' : 'json',
    })
    return response.data
  },
}