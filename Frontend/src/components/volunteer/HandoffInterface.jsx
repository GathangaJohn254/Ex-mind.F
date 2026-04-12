import React, { useState, useEffect } from 'react'
import { MessageCircle, Send, User, Clock, AlertTriangle, CheckCircle, Phone, Video } from 'lucide-react'
import { formatRelativeTime } from '../../utils/helpers'
import Button from '../common/Button'
import { chatService } from '../../services/chat'

const HandoffInterface = ({ conversation, user, onComplete }) => {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)

  useEffect(() => {
    if (conversation?.messages) {
      setMessages(conversation.messages)
    }
  }, [conversation])

  const sendMessage = async () => {
    if (!input.trim()) return
    
    setIsLoading(true)
    try {
      const newMessage = {
        id: Date.now(),
        sender: 'volunteer',
        content: input,
        timestamp: new Date().toISOString(),
      }
      setMessages(prev => [...prev, newMessage])
      setInput('')
      
      // Send to backend
      await chatService.sendVolunteerMessage(conversation.conv_id, input)
    } catch (error) {
      console.error('Failed to send message:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleComplete = () => {
    if (confirm('Mark this session as complete?')) {
      onComplete?.()
    }
  }

  return (
    <div className="flex flex-col h-full">
      {/* User Info Header */}
      <div className="bg-gray-50 rounded-t-xl p-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center">
              <User className="h-5 w-5 text-primary-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">{user?.full_name || 'User'}</h3>
              <div className="flex items-center space-x-2 text-xs text-gray-500">
                <span className="flex items-center">
                  <Clock className="h-3 w-3 mr-1" />
                  Active {formatRelativeTime(conversation?.started_at)}
                </span>
                {conversation?.crisis_flag && (
                  <span className="flex items-center text-red-600">
                    <AlertTriangle className="h-3 w-3 mr-1" />
                    Crisis Mode
                  </span>
                )}
              </div>
            </div>
          </div>
          <div className="flex space-x-2">
            <button className="p-2 text-gray-500 hover:text-primary-600 rounded-lg hover:bg-gray-100">
              <Phone className="h-4 w-4" />
            </button>
            <button className="p-2 text-gray-500 hover:text-primary-600 rounded-lg hover:bg-gray-100">
              <Video className="h-4 w-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3 min-h-[300px]">
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`flex ${msg.sender === 'volunteer' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[80%] rounded-2xl px-4 py-2 ${
                msg.sender === 'volunteer'
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-100 text-gray-900'
              }`}
            >
              <p className="text-sm">{msg.content}</p>
              <p className={`text-xs mt-1 ${msg.sender === 'volunteer' ? 'text-white/70' : 'text-gray-400'}`}>
                {formatRelativeTime(msg.timestamp)}
              </p>
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="flex justify-end">
            <div className="bg-gray-100 rounded-2xl px-4 py-2">
              <div className="flex space-x-1">
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" />
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }} />
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }} />
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Input Area */}
      <div className="border-t border-gray-200 p-4 bg-white rounded-b-xl">
        <div className="flex space-x-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && !e.shiftKey && (e.preventDefault(), sendMessage())}
            placeholder="Type your message..."
            rows={2}
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 resize-none"
          />
          <button
            onClick={sendMessage}
            disabled={!input.trim() || isLoading}
            className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors disabled:opacity-50"
          >
            <Send className="h-5 w-5" />
          </button>
        </div>
        <div className="flex justify-between mt-3">
          <div className="flex items-center text-xs text-gray-500">
            <CheckCircle className="h-3 w-3 mr-1" />
            End-to-end encrypted
          </div>
          <Button size="sm" variant="outline" onClick={handleComplete}>
            Complete Session
          </Button>
        </div>
      </div>
    </div>
  )
}

export default HandoffInterface