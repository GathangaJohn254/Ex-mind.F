import api from './api'

export const circleSupportService = {
  inviteMember: async (email, relationship, nickname = null) => {
    const response = await api.post('/circle/invite', { email, relationship, nickname })
    return response.data.data
  },

  acceptInvitation: async (token) => {
    const response = await api.post('/circle/accept', { token })
    return response.data.data
  },

  removeMember: async (memberId) => {
    const response = await api.delete(`/circle/members/${memberId}`)
    return response.data
  },

  getCircle: async () => {
    const response = await api.get('/circle')
    return response.data.data
  },

  updatePermissions: async (memberId, permissions) => {
    const response = await api.put(`/circle/members/${memberId}/permissions`, permissions)
    return response.data.data
  },

  getCircleActivity: async (limit = 20) => {
    const response = await api.get('/circle/activity', { params: { limit } })
    return response.data.data
  },
}