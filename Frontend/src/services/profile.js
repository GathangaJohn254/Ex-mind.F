import api from './api'

export const profileService = {
  getProfile: async () => {
    const response = await api.get('/users/profile')
    return response.data.data
  },

  updateProfile: async (data) => {
    const response = await api.put('/users/profile', data)
    return response.data.data
  },

  changeEmail: async (newEmail, password) => {
    const response = await api.post('/users/change-email', { new_email: newEmail, password })
    return response.data
  },

  changePhone: async (newPhone, password) => {
    const response = await api.post('/users/change-phone', { new_phone: newPhone, password })
    return response.data
  },

  getStats: async () => {
    const response = await api.get('/users/stats')
    return response.data.data
  },

  deleteAccount: async (password) => {
    const response = await api.post('/users/delete-account', { password })
    return response.data
  },
}