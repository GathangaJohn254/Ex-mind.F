import React, { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { journalService } from '../services/journal'
import { BookOpen, Plus, Search, Edit, Trash2, ChevronRight, Heart } from 'lucide-react'
import { formatDate } from '../utils/helpers'
import { toast } from 'react-hot-toast'
import ReactMarkdown from 'react-markdown'

const JournalPage = () => {
  const { user } = useAuth()
  const queryClient = useQueryClient()
  const [selectedEntry, setSelectedEntry] = useState(null)
  const [isEditing, setIsEditing] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [formData, setFormData] = useState({
    title: '',
    content: '',
    entry_type: 'personal',
    tags: [],
  })

  const { data, isLoading } = useQuery(
    ['journalEntries', searchQuery],
    () => journalService.getEntries({ search: searchQuery }),
    { enabled: !!user }
  )

  const createMutation = useMutation(
    (data) => journalService.createEntry(data),
    {
      onSuccess: () => {
        queryClient.invalidateQueries(['journalEntries'])
        toast.success('Journal entry saved!')
        resetForm()
      },
      onError: () => toast.error('Failed to save entry')
    }
  )

  const updateMutation = useMutation(
    ({ id, data }) => journalService.updateEntry(id, data),
    {
      onSuccess: () => {
        queryClient.invalidateQueries(['journalEntries'])
        toast.success('Journal entry updated!')
        resetForm()
      },
      onError: () => toast.error('Failed to update entry')
    }
  )

  const deleteMutation = useMutation(
    (id) => journalService.deleteEntry(id),
    {
      onSuccess: () => {
        queryClient.invalidateQueries(['journalEntries'])
        toast.success('Journal entry deleted')
        setSelectedEntry(null)
      },
      onError: () => toast.error('Failed to delete entry')
    }
  )

  const resetForm = () => {
    setFormData({ title: '', content: '', entry_type: 'personal', tags: [] })
    setIsEditing(false)
    setSelectedEntry(null)
  }

  const handleEdit = (entry) => {
    setSelectedEntry(entry)
    setFormData({
      title: entry.title || '',
      content: entry.content,
      entry_type: entry.entry_type,
      tags: entry.tags || [],
    })
    setIsEditing(true)
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    if (isEditing && selectedEntry) {
      updateMutation.mutate({ id: selectedEntry.journal_id, data: formData })
    } else {
      createMutation.mutate(formData)
    }
  }

  const getSentimentColor = (label) => {
    if (label === 'positive') return 'text-green-600 bg-green-50'
    if (label === 'negative') return 'text-red-600 bg-red-50'
    return 'text-gray-600 bg-gray-50'
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Journal</h1>
          <p className="text-gray-600 mt-1">Capture your thoughts, feelings, and reflections</p>
        </div>
        {!isEditing && (
          <button
            onClick={() => setIsEditing(true)}
            className="flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
          >
            <Plus className="h-4 w-4 mr-2" />
            New Entry
          </button>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Journal List */}
        <div className="lg:col-span-1 space-y-4">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search entries..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>

          {isLoading ? (
            <div className="flex justify-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
            </div>
          ) : data?.entries?.length === 0 ? (
            <div className="text-center py-12 bg-white rounded-xl border border-gray-100">
              <BookOpen className="h-12 w-12 text-gray-300 mx-auto mb-3" />
              <p className="text-gray-500">No journal entries yet</p>
              <button
                onClick={() => setIsEditing(true)}
                className="mt-2 text-primary-600 hover:text-primary-700"
              >
                Write your first entry
              </button>
            </div>
          ) : (
            <div className="space-y-3">
              {data?.entries?.map((entry) => (
                <div
                  key={entry.journal_id}
                  onClick={() => handleEdit(entry)}
                  className={`p-4 bg-white rounded-xl border cursor-pointer transition-all hover:shadow-md
                    ${selectedEntry?.journal_id === entry.journal_id ? 'border-primary-500 shadow-md' : 'border-gray-100'}`}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h3 className="font-medium text-gray-900">{entry.title || 'Untitled'}</h3>
                      <p className="text-sm text-gray-500 mt-1">{formatDate(entry.created_at)}</p>
                      <p className="text-sm text-gray-600 mt-2 line-clamp-2">{entry.content.substring(0, 100)}</p>
                      {entry.sentiment_label && (
                        <span className={`inline-block mt-2 px-2 py-0.5 text-xs rounded-full ${getSentimentColor(entry.sentiment_label)}`}>
                          {entry.sentiment_label}
                        </span>
                      )}
                    </div>
                    <ChevronRight className="h-5 w-5 text-gray-400" />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Editor/Viewer */}
        <div className="lg:col-span-2">
          {isEditing ? (
            <form onSubmit={handleSubmit} className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Title</label>
                  <input
                    type="text"
                    value={formData.title}
                    onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                    placeholder="Entry title (optional)"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Entry Type</label>
                  <select
                    value={formData.entry_type}
                    onChange={(e) => setFormData({ ...formData, entry_type: e.target.value })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  >
                    <option value="personal">Personal</option>
                    <option value="gratitude">Gratitude</option>
                    <option value="reflection">Reflection</option>
                    <option value="therapy">Therapy Notes</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Content</label>
                  <textarea
                    value={formData.content}
                    onChange={(e) => setFormData({ ...formData, content: e.target.value })}
                    rows={12}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                    placeholder="Write your thoughts here..."
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Tags (comma separated)</label>
                  <input
                    type="text"
                    value={formData.tags.join(', ')}
                    onChange={(e) => setFormData({ ...formData, tags: e.target.value.split(',').map(t => t.trim()).filter(t => t) })}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                    placeholder="anxiety, stress, gratitude"
                  />
                </div>

                <div className="flex justify-end space-x-3">
                  <button
                    type="button"
                    onClick={resetForm}
                    className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={createMutation.isLoading || updateMutation.isLoading}
                    className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors disabled:opacity-50"
                  >
                    {createMutation.isLoading || updateMutation.isLoading ? 'Saving...' : 'Save Entry'}
                  </button>
                </div>
              </div>
            </form>
          ) : selectedEntry ? (
            <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <h2 className="text-xl font-bold text-gray-900">{selectedEntry.title || 'Untitled'}</h2>
                  <p className="text-sm text-gray-500 mt-1">{formatDate(selectedEntry.created_at)}</p>
                </div>
                <div className="flex space-x-2">
                  <button
                    onClick={() => handleEdit(selectedEntry)}
                    className="p-2 text-gray-500 hover:text-primary-600 hover:bg-primary-50 rounded-lg transition-colors"
                  >
                    <Edit className="h-4 w-4" />
                  </button>
                  <button
                    onClick={() => {
                      if (confirm('Are you sure you want to delete this entry?')) {
                        deleteMutation.mutate(selectedEntry.journal_id)
                      }
                    }}
                    className="p-2 text-gray-500 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>

              {selectedEntry.sentiment_label && (
                <div className={`inline-flex items-center space-x-2 px-3 py-1 rounded-full text-sm mb-4 ${getSentimentColor(selectedEntry.sentiment_label)}`}>
                  <Heart className="h-3 w-3" />
                  <span>Sentiment: {selectedEntry.sentiment_label}</span>
                </div>
              )}

              <div className="prose prose-sm max-w-none">
                <ReactMarkdown>{selectedEntry.content}</ReactMarkdown>
              </div>

              {selectedEntry.tags?.length > 0 && (
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <p className="text-sm text-gray-500">Tags:</p>
                  <div className="flex flex-wrap gap-2 mt-2">
                    {selectedEntry.tags.map(tag => (
                      <span key={tag} className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded-full">
                        #{tag}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="bg-white rounded-xl p-12 text-center border border-gray-100">
              <BookOpen className="h-16 w-16 text-gray-300 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">Select or create a journal entry</h3>
              <p className="text-gray-500">Choose an entry from the list or write a new one</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default JournalPage