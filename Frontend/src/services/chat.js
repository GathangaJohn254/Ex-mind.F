import api from './api'

export const chatService = {
  sendMessage: async (message, conversationId = null) => {
    const response = await api.post('/chat/message', { message, conversation_id: conversationId })
    return response.data.data
  },

  sendVoiceMessage: async (audioBlob, language = 'en') => {
    const formData = new FormData()
    formData.append('audio', audioBlob)
    formData.append('language', language)
    const response = await api.post('/chat/voice', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return response.data.data
  },

  getConversations: async (page = 1, perPage = 20) => {
    const response = await api.get('/chat/conversations', {
      params: { page, per_page: perPage },
    })
    return response.data
  },

  getConversation: async (conversationId) => {
    const response = await api.get(`/chat/conversations/${conversationId}`)
    return response.data.data
  },

  endConversation: async (conversationId) => {
    const response = await api.post(`/chat/conversations/${conversationId}/end`)
    return response.data
  },
}