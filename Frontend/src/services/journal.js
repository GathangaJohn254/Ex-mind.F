import api from './api'

export const journalService = {
  createEntry: async (data) => {
    const response = await api.post('/journal', data)
    return response.data.data
  },

  updateEntry: async (entryId, data) => {
    const response = await api.put(`/journal/${entryId}`, data)
    return response.data.data
  },

  getEntry: async (entryId) => {
    const response = await api.get(`/journal/${entryId}`)
    return response.data.data
  },

  getEntries: async (params = {}) => {
    const response = await api.get('/journal', { params })
    return response.data
  },

  deleteEntry: async (entryId) => {
    const response = await api.delete(`/journal/${entryId}`)
    return response.data
  },

  shareEntry: async (entryId, shareWith) => {
    const response = await api.post(`/journal/${entryId}/share`, { share_with: shareWith })
    return response.data
  },
}