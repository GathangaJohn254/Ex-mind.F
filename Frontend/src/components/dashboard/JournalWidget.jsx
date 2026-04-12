import React from 'react'
import { Link } from 'react-router-dom'
import { BookOpen, ChevronRight } from 'lucide-react'
import { formatRelativeTime } from '../../utils/helpers'

const JournalWidget = ({ entries, isLoading }) => {
  if (isLoading) {
    return (
      <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
        <div className="animate-pulse">
          <div className="h-4 bg-gray-200 rounded w-1/3 mb-4"></div>
          <div className="space-y-3">
            <div className="h-12 bg-gray-200 rounded"></div>
            <div className="h-12 bg-gray-200 rounded"></div>
          </div>
        </div>
      </div>
    )
  }

  const recentEntries = entries?.slice(0, 3) || []

  return (
    <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-2">
          <BookOpen className="h-5 w-5 text-primary-600" />
          <h3 className="font-semibold text-gray-900">Recent Journal</h3>
        </div>
        <Link to="/journal" className="text-sm text-primary-600 hover:text-primary-700">
          Write New
        </Link>
      </div>

      <div className="space-y-3">
        {recentEntries.map((entry) => (
          <Link
            key={entry.journal_id}
            to={`/journal/${entry.journal_id}`}
            className="block p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
          >
            <p className="font-medium text-gray-900 truncate">{entry.title || 'Untitled'}</p>
            <p className="text-sm text-gray-600 line-clamp-2 mt-1">{entry.content}</p>
            <p className="text-xs text-gray-400 mt-2">{formatRelativeTime(entry.created_at)}</p>
          </Link>
        ))}
      </div>

      {recentEntries.length === 0 && (
        <div className="text-center py-6">
          <p className="text-gray-500">No journal entries yet</p>
          <Link to="/journal" className="text-sm text-primary-600 mt-2 inline-block">
            Write your first entry
            <ChevronRight className="h-4 w-4 inline ml-1" />
          </Link>
        </div>
      )}
    </div>
  )
}

export default JournalWidget