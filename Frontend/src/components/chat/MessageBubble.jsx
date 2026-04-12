import React from 'react'
import { formatRelativeTime } from '../../utils/helpers'

const MessageBubble = ({ message }) => {
  const isUser = message.role === 'user'
  const isCrisis = message.crisisDetected

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-[80%] rounded-2xl px-4 py-2 ${
          isUser
            ? 'bg-primary-600 text-white'
            : isCrisis
            ? 'bg-red-100 text-red-900 border border-red-300'
            : 'bg-white text-gray-900 border border-gray-200'
        }`}
      >
        <p className="whitespace-pre-wrap">{message.content}</p>
        <p className={`text-xs mt-1 ${isUser ? 'text-white/70' : 'text-gray-400'}`}>
          {formatRelativeTime(message.timestamp)}
        </p>
      </div>
    </div>
  )
}

export default MessageBubble