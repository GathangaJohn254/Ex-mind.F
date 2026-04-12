import React, { useState } from 'react'
import { Save, X, Eye, EyeOff, Tag, Heart, BookOpen, Brain } from 'lucide-react'
import Button from '../common/Button'
import ReactMarkdown from 'react-markdown'

const JournalEditor = ({ initialData, onSubmit, onCancel, isSubmitting }) => {
  const [formData, setFormData] = useState({
    title: initialData?.title || '',
    content: initialData?.content || '',
    entry_type: initialData?.entry_type || 'personal',
    tags: initialData?.tags || [],
    is_private: initialData?.is_private !== false,
  })
  const [tagInput, setTagInput] = useState('')
  const [previewMode, setPreviewMode] = useState(false)

  const entryTypes = [
    { value: 'personal', label: 'Personal', icon: BookOpen },
    { value: 'gratitude', label: 'Gratitude', icon: Heart },
    { value: 'reflection', label: 'Reflection', icon: Brain },
  ]

  const addTag = () => {
    if (tagInput.trim() && !formData.tags.includes(tagInput.trim()) && formData.tags.length < 10) {
      setFormData({
        ...formData,
        tags: [...formData.tags, tagInput.trim()]
      })
      setTagInput('')
    }
  }

  const removeTag = (tagToRemove) => {
    setFormData({
      ...formData,
      tags: formData.tags.filter(tag => tag !== tagToRemove)
    })
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!formData.content.trim()) return
    onSubmit(formData)
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {/* Title */}
      <div>
        <input
          type="text"
          value={formData.title}
          onChange={(e) => setFormData({ ...formData, title: e.target.value })}
          placeholder="Entry title (optional)"
          className="w-full px-4 py-2 text-lg font-medium border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
        />
      </div>

      {/* Entry Type & Privacy */}
      <div className="flex items-center justify-between">
        <div className="flex space-x-2">
          {entryTypes.map(type => (
            <button
              key={type.value}
              type="button"
              onClick={() => setFormData({ ...formData, entry_type: type.value })}
              className={`flex items-center px-3 py-1.5 rounded-lg text-sm transition-colors ${
                formData.entry_type === type.value
                  ? 'bg-primary-100 text-primary-700 border border-primary-200'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              <type.icon className="h-4 w-4 mr-1" />
              {type.label}
            </button>
          ))}
        </div>
        <button
          type="button"
          onClick={() => setFormData({ ...formData, is_private: !formData.is_private })}
          className={`flex items-center px-3 py-1.5 rounded-lg text-sm transition-colors ${
            formData.is_private
              ? 'bg-gray-100 text-gray-600'
              : 'bg-primary-100 text-primary-700'
          }`}
        >
          {formData.is_private ? (
            <>
              <EyeOff className="h-4 w-4 mr-1" />
              Private
            </>
          ) : (
            <>
              <Eye className="h-4 w-4 mr-1" />
              Public
            </>
          )}
        </button>
      </div>

      {/* Content Editor / Preview Toggle */}
      <div className="flex justify-end space-x-2">
        <button
          type="button"
          onClick={() => setPreviewMode(false)}
          className={`px-3 py-1 text-sm rounded-lg ${!previewMode ? 'bg-primary-100 text-primary-700' : 'text-gray-500'}`}
        >
          Write
        </button>
        <button
          type="button"
          onClick={() => setPreviewMode(true)}
          className={`px-3 py-1 text-sm rounded-lg ${previewMode ? 'bg-primary-100 text-primary-700' : 'text-gray-500'}`}
        >
          Preview
        </button>
      </div>

      {/* Content */}
      {!previewMode ? (
        <textarea
          value={formData.content}
          onChange={(e) => setFormData({ ...formData, content: e.target.value })}
          rows={12}
          className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 font-mono text-sm"
          placeholder="Write your thoughts here... (Markdown supported)"
          required
        />
      ) : (
        <div className="min-h-[300px] p-4 border border-gray-200 rounded-lg bg-gray-50 prose prose-sm max-w-none">
          {formData.content ? (
            <ReactMarkdown>{formData.content}</ReactMarkdown>
          ) : (
            <p className="text-gray-400 italic">Nothing to preview</p>
          )}
        </div>
      )}

      {/* Tags */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1 flex items-center">
          <Tag className="h-4 w-4 mr-1" />
          Tags
        </label>
        <div className="flex space-x-2">
          <input
            type="text"
            value={tagInput}
            onChange={(e) => setTagInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addTag())}
            placeholder="Add a tag"
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
          <button
            type="button"
            onClick={addTag}
            className="px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200"
          >
            Add
          </button>
        </div>
        {formData.tags.length > 0 && (
          <div className="flex flex-wrap gap-2 mt-2">
            {formData.tags.map(tag => (
              <span
                key={tag}
                className="px-2 py-1 bg-gray-100 text-gray-700 text-sm rounded-full flex items-center"
              >
                #{tag}
                <button
                  type="button"
                  onClick={() => removeTag(tag)}
                  className="ml-2 text-gray-400 hover:text-red-500"
                >
                  ×
                </button>
              </span>
            ))}
          </div>
        )}
      </div>

      {/* Actions */}
      <div className="flex justify-end space-x-3 pt-4 border-t border-gray-100">
        <Button type="button" variant="outline" onClick={onCancel}>
          <X className="h-4 w-4 mr-2" />
          Cancel
        </Button>
        <Button type="submit" loading={isSubmitting}>
          <Save className="h-4 w-4 mr-2" />
          Save Entry
        </Button>
      </div>
    </form>
  )
}

export default JournalEditor