import React from 'react'
import { formatDate, formatRelativeTime } from '../../utils/helpers'
import { Heart, BookOpen, Calendar, Tag, Edit, Trash2, Lock, Globe } from 'lucide-react'
import ReactMarkdown from 'react-markdown'

const JournalEntry = ({ entry, onEdit, onDelete, onShare }) => {
  const getEntryTypeIcon = (type) => {
    switch(type) {
      case 'gratitude': return <Heart className="h-4 w-4 text-pink-500" />
      case 'reflection': return <BookOpen className="h-4 w-4 text-blue-500" />
      default: return <BookOpen className="h-4 w-4 text-gray-500" />
    }
  }

  const getSentimentColor = (label) => {
    if (label === 'positive') return 'text-green-600 bg-green-50'
    if (label === 'negative') return 'text-red-600 bg-red-50'
    return 'text-gray-600 bg-gray-50'
  }

  return (
    <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1">
          <div className="flex items-center space-x-2 mb-2">
            {getEntryTypeIcon(entry.entry_type)}
            <span className="text-xs text-gray-500 capitalize">{entry.entry_type}</span>
            <span className="text-xs text-gray-300">•</span>
            <span className="text-xs text-gray-500 flex items-center">
              <Calendar className="h-3 w-3 mr-1" />
              {formatDate(entry.created_at)}
            </span>
            <span className="text-xs text-gray-400">{formatRelativeTime(entry.created_at)}</span>
          </div>
          <h3 className="text-lg font-semibold text-gray-900">{entry.title || 'Untitled'}</h3>
        </div>
        <div className="flex items-center space-x-1">
          <button
            onClick={() => onShare?.(entry)}
            className="p-2 text-gray-400 hover:text-primary-600 rounded-lg hover:bg-gray-100"
            title="Share"
          >
            {entry.is_private ? <Lock className="h-4 w-4" /> : <Globe className="h-4 w-4" />}
          </button>
          <button
            onClick={() => onEdit?.(entry)}
            className="p-2 text-gray-400 hover:text-primary-600 rounded-lg hover:bg-gray-100"
            title="Edit"
          >
            <Edit className="h-4 w-4" />
          </button>
          <button
            onClick={() => onDelete?.(entry.journal_id)}
            className="p-2 text-gray-400 hover:text-red-600 rounded-lg hover:bg-gray-100"
            title="Delete"
          >
            <Trash2 className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Content */}
      <div className="prose prose-sm max-w-none mb-4">
        <ReactMarkdown>{entry.content}</ReactMarkdown>
      </div>

      {/* Footer */}
      <div className="flex items-center justify-between pt-4 border-t border-gray-100">
        <div className="flex items-center space-x-3">
          {entry.sentiment_label && (
            <span className={`px-2 py-1 text-xs rounded-full ${getSentimentColor(entry.sentiment_label)}`}>
              {entry.sentiment_label} sentiment
            </span>
          )}
          {entry.tags?.length > 0 && (
            <div className="flex items-center space-x-1">
              <Tag className="h-3 w-3 text-gray-400" />
              <div className="flex flex-wrap gap-1">
                {entry.tags.map(tag => (
                  <span key={tag} className="text-xs text-gray-500">#{tag}</span>
                ))}
              </div>
            </div>
          )}
        </div>
        {entry.summary && (
          <p className="text-xs text-gray-400 italic">{entry.summary}</p>
        )}
      </div>
    </div>
  )
}

export default JournalEntry