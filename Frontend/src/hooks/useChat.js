import { useState, useEffect, useCallback } from 'react'
import { chatService } from '../services/chat'
import { wsService } from '../services/websocket'

export const useChat = (conversationId = null) => {
  const [messages, setMessages] = useState([])
  const [isTyping, setIsTyping] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [conversation, setConversation] = useState(null)

  useEffect(() => {
    if (conversationId) {
      loadConversation()
    }
  }, [conversationId])

  useEffect(() => {
    wsService.addListener('message', handleWebSocketMessage)
    return () => {
      wsService.removeListener('message', handleWebSocketMessage)
    }
  }, [])

  const loadConversation = async () => {
    if (!conversationId) return
    setIsLoading(true)
    try {
      const data = await chatService.getConversation(conversationId)
      setConversation(data)
      setMessages(data.messages || [])
    } catch (error) {
      console.error('Failed to load conversation:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const sendMessage = async (message) => {
    if (!message.trim()) return

    const tempMessage = {
      id: Date.now(),
      role: 'user',
      content: message,
      timestamp: new Date().toISOString(),
      temp: true,
    }
    setMessages(prev => [...prev, tempMessage])

    setIsTyping(true)
    try {
      const response = await chatService.sendMessage(message, conversationId)
      const aiMessage = {
        id: response.conversation_id + Date.now(),
        role: 'ai',
        content: response.response,
        timestamp: new Date().toISOString(),
        crisisDetected: response.crisis_detected,
      }
      setMessages(prev => [...prev.filter(m => m.id !== tempMessage.id), aiMessage])
      if (response.conversation_id && !conversationId) {
        setConversation({ conv_id: response.conversation_id, session_id: response.session_id })
      }
      return response
    } catch (error) {
      console.error('Failed to send message:', error)
      setMessages(prev => prev.filter(m => m.id !== tempMessage.id))
      throw error
    } finally {
      setIsTyping(false)
    }
  }

  const handleWebSocketMessage = (data) => {
    if (data.conversation_id === conversationId) {
      setMessages(prev => [...prev, {
        role: data.sender,
        content: data.content,
        timestamp: data.timestamp,
      }])
    }
  }

  const endConversation = async () => {
    if (conversationId) {
      await chatService.endConversation(conversationId)
    }
  }

  return {
    messages,
    isTyping,
    isLoading,
    conversation,
    sendMessage,
    endConversation,
  }
}