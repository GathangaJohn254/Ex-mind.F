import React, { useState } from 'react'
import { Search, Filter, Calendar, BookOpen, Heart, Brain } from 'lucide-react'
import JournalEntry from './JournalEntry'
import { formatDate } from '../../utils/helpers'

const JournalList = ({ entries, isLoading, onEdit, onDelete, onShare }) => {
  const [searchQuery, setSearchQuery] = useState('')
  const [filterType, setFilterType] = useState('all')
  const [sortBy, setSortBy] = useState('date')

  const filteredEntries = entries?.filter(entry => {
    if (filterType !== 'all' && entry.entry_type !== filterType) return false
    if (searchQuery) {
      const searchLower = searchQuery.toLowerCase()
      return entry.title?.toLowerCase().includes(searchLower) ||
             entry.content.toLowerCase().includes(searchLower) ||
             entry.tags?.some(tag => tag.toLowerCase().includes(searchLower))
    }
    return true
  }).sort((a, b) => {
    if (sortBy === 'date') {
      return new Date(b.created_at) - new Date(a.created_at)
    }
    if (sortBy === 'sentiment') {
      return (b.sentiment_score || 0) - (a.sentiment_score || 0)
    }
    return 0
  })

  const filterOptions = [
    { value: 'all', label: 'All', icon: BookOpen },
    { value: 'personal', label: 'Personal', icon: BookOpen },
    { value: 'gratitude', label: 'Gratitude', icon: Heart },
    { value: 'reflection', label: 'Reflection', icon: Brain },
  ]

  if (isLoading) {
    return (
      <div className="space-y-4">
        {[1, 2, 3].map(i => (
          <div key={i} className="animate-pulse bg-white rounded-xl p-6">
            <div className="h-4 bg-gray-200 rounded w-1/4 mb-4"></div>
            <div className="h-6 bg-gray-200 rounded w-3/4 mb-2"></div>
            <div className="h-20 bg-gray-200 rounded"></div>
          </div>
        ))}
      </div>
    )
  }

  return (
    <div className="space-y-4">
      {/* Search and Filters */}
      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search by title, content, or tags..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>
        <div className="flex space-x-2">
          {filterOptions.map(option => (
            <button
              key={option.value}
              onClick={() => setFilterType(option.value)}
              className={`flex items-center px-3 py-2 rounded-lg text-sm transition-colors ${
                filterType === option.value
                  ? 'bg-primary-100 text-primary-700'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              <option.icon className="h-4 w-4 mr-1" />
              {option.label}
            </button>
          ))}
        </div>
        <select
          value={sortBy}
          onChange={(e) => setSortBy(e.target.value)}
          className="px-3 py-2 border border-gray-300 rounded-lg bg-white text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
        >
          <option value="date">Sort by Date</option>
          <option value="sentiment">Sort by Sentiment</option>
        </select>
      </div>

      {/* Stats */}
      <div className="flex items-center justify-between text-sm text-gray-500">
        <div className="flex items-center space-x-2">
          <BookOpen className="h-4 w-4" />
          <span>{filteredEntries?.length || 0} entries</span>
        </div>
        <div className="flex items-center space-x-2">
          <Calendar className="h-4 w-4" />
          <span>
            {entries?.length > 0 && `Last entry: ${formatDate(entries[0]?.created_at)}`}
          </span>
        </div>
      </div>

      {/* Entries */}
      {filteredEntries?.length === 0 ? (
        <div className="text-center py-12 bg-white rounded-xl border border-gray-100">
          <BookOpen className="h-12 w-12 text-gray-300 mx-auto mb-3" />
          <p className="text-gray-500">No journal entries found</p>
          {searchQuery && (
            <button
              onClick={() => setSearchQuery('')}
              className="mt-2 text-primary-600 hover:text-primary-700"
            >
              Clear search
            </button>
          )}
        </div>
      ) : (
        <div className="space-y-4">
          {filteredEntries.map(entry => (
            <JournalEntry
              key={entry.journal_id}
              entry={entry}
              onEdit={onEdit}
              onDelete={onDelete}
              onShare={onShare}
            />
          ))}
        </div>
      )}
    </div>
  )
}

export default JournalList