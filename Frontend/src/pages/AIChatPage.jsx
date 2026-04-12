import React, { useState, useRef, useEffect } from 'react'
import { useAuth } from '../context/AuthContext'
import { useMutation, useQuery, useQueryClient } from 'react-query'
import { chatService } from '../services/chat'
import { MessageCircle, Send, Mic, MicOff, Volume2, VolumeX } from 'lucide-react'
import { formatRelativeTime } from '../utils/helpers'
import VoiceRecorder from '../components/chat/VoiceRecorder'
import CrisisAlert from '../components/chat/crisisAlert'

const AIChatPage = () => {
  const { user } = useAuth()
  const queryClient = useQueryClient()
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [conversationId, setConversationId] = useState(null)
  const [isVoiceMode, setIsVoiceMode] = useState(false)
  const [showCrisisAlert, setShowCrisisAlert] = useState(false)
  const [crisisData, setCrisisData] = useState(null)
  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)

  const { data: conversations } = useQuery(
    'conversations',
    () => chatService.getConversations(),
    { enabled: !!user }
  )

  const sendMessageMutation = useMutation(
    ({ message, conversationId }) => chatService.sendMessage(message, conversationId),
    {
      onSuccess: (data) => {
        setMessages(prev => [
          ...prev,
          { role: 'user', content: input, timestamp: new Date().toISOString() },
          { role: 'ai', content: data.response, timestamp: new Date().toISOString(), crisisDetected: data.crisis_detected }
        ])
        setInput('')
        if (data.crisis_detected) {
          setCrisisData({ message: data.response, riskLevel: data.risk_level })
          setShowCrisisAlert(true)
        }
        if (!conversationId && data.conversation_id) {
          setConversationId(data.conversation_id)
          queryClient.invalidateQueries('conversations')
        }
      }
    }
  )

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  useEffect(() => {
    if (inputRef.current) {
      inputRef.current.focus()
    }
  }, [])

  const handleSendMessage = () => {
    if (!input.trim()) return
    sendMessageMutation.mutate({ message: input, conversationId })
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSendMessage()
    }
  }

  const handleVoiceInput = (text) => {
    setInput(text)
    setTimeout(() => handleSendMessage(), 100)
  }

  const handleCrisisHandoff = () => {
    setShowCrisisAlert(false)
    // Trigger volunteer handoff
    window.location.href = '/volunteer'
  }

  return (
    <div className="flex flex-col h-[calc(100vh-8rem)]">
      {/* Header */}
      <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 mb-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center">
              <MessageCircle className="h-5 w-5 text-primary-600" />
            </div>
            <div>
              <h1 className="text-lg font-semibold text-gray-900">AI Wellness Companion</h1>
              <p className="text-sm text-gray-500">Always here to listen and support you</p>
            </div>
          </div>
          <button
            onClick={() => setIsVoiceMode(!isVoiceMode)}
            className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
          >
            {isVoiceMode ? (
              <Mic className="h-5 w-5 text-primary-600" />
            ) : (
              <MicOff className="h-5 w-5 text-gray-500" />
            )}
          </button>
        </div>
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto bg-gray-50 rounded-xl p-4 space-y-4">
        {messages.length === 0 && (
          <div className="text-center py-12">
            <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <MessageCircle className="h-8 w-8 text-primary-600" />
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">Welcome to Ex-Mind AI</h3>
            <p className="text-gray-500 max-w-md mx-auto">
              I'm your AI wellness companion. I'm here to listen, support you, and help you navigate your feelings.
              How are you feeling today?
            </p>
          </div>
        )}

        {messages.map((msg, index) => (
          <div
            key={index}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[80%] rounded-2xl px-4 py-2 ${
                msg.role === 'user'
                  ? 'bg-primary-600 text-white'
                  : msg.crisisDetected
                  ? 'bg-red-100 text-red-900 border border-red-300'
                  : 'bg-white text-gray-900 border border-gray-200'
              }`}
            >
              <p className="whitespace-pre-wrap">{msg.content}</p>
              <p className={`text-xs mt-1 ${msg.role === 'user' ? 'text-white/70' : 'text-gray-400'}`}>
                {formatRelativeTime(msg.timestamp)}
              </p>
            </div>
          </div>
        ))}

        {sendMessageMutation.isLoading && (
          <div className="flex justify-start">
            <div className="bg-white rounded-2xl px-4 py-2 border border-gray-200">
              <div className="flex space-x-1">
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="mt-4 bg-white rounded-xl p-4 shadow-sm border border-gray-100">
        {isVoiceMode ? (
          <VoiceRecorder onTranscript={handleVoiceInput} />
        ) : (
          <div className="flex space-x-2">
            <textarea
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type your message here..."
              rows={1}
              className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 resize-none"
              style={{ minHeight: '44px' }}
            />
            <button
              onClick={handleSendMessage}
              disabled={!input.trim() || sendMessageMutation.isLoading}
              className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors disabled:opacity-50"
            >
              <Send className="h-5 w-5" />
            </button>
          </div>
        )}
      </div>

      {/* Crisis Alert Modal */}
      <CrisisAlert
        isOpen={showCrisisAlert}
        onClose={() => setShowCrisisAlert(false)}
        onHandoff={handleCrisisHandoff}
        data={crisisData}
      />
    </div>
  )
}

export default AIChatPage