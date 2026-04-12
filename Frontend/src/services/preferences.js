import api from './api'

export const preferencesService = {
  getPreferences: async () => {
    const response = await api.get('/preferences')
    return response.data.data
  },

  updatePreferences: async (data) => {
    const response = await api.put('/preferences', data)
    return response.data.data
  },

  resetPreferences: async () => {
    const response = await api.post('/preferences/reset')
    return response.data
  },
}