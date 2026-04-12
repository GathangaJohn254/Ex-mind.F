import api from './api'

export const notificationService = {
  getNotifications: async (page = 1, perPage = 20, unreadOnly = false) => {
    const params = { page, per_page: perPage }
    if (unreadOnly) params.unread_only = true
    const response = await api.get('/notifications', { params })
    return response.data
  },

  markAsRead: async (notificationIds) => {
    const response = await api.post('/notifications/read', { notification_ids: notificationIds })
    return response.data
  },

  markAllAsRead: async () => {
    const response = await api.post('/notifications/read-all')
    return response.data
  },

  getUnreadCount: async () => {
    const response = await api.get('/notifications/unread-count')
    return response.data.data
  },

  deleteNotification: async (notificationId) => {
    const response = await api.delete(`/notifications/${notificationId}`)
    return response.data
  },

  getPreferences: async () => {
    const response = await api.get('/notifications/preferences')
    return response.data.data
  },

  updatePreferences: async (preferences) => {
    const response = await api.put('/notifications/preferences', preferences)
    return response.data.data
  },
}