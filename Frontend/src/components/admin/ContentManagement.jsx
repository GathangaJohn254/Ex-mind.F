import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { learnGrowService } from '../../services/learn-grow'
import { Plus, Edit2, Trash2, Eye, Globe, Lock } from 'lucide-react'
import Modal from '../common/Modal'
import Button from '../common/Button'
import { toast } from 'react-hot-toast'

const ContentManagement = () => {
  const [showModal, setShowModal] = useState(false)
  const [editingResource, setEditingResource] = useState(null)
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    content_type: 'article',
    category: '',
    difficulty_level: 'beginner',
    is_published: true,
    is_featured: false,
    is_premium: false,
    content: '',
    video_url: '',
    audio_url: '',
    duration_minutes: null,
  })
  const queryClient = useQueryClient()

  const { data: resources, isLoading } = useQuery('allResources', () => learnGrowService.getResources({ page: 1, perPage: 50 }))

  const createMutation = useMutation(
    (data) => learnGrowService.createResource(data),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('allResources')
        toast.success('Resource created')
        resetForm()
        setShowModal(false)
      },
    }
  )

  const updateMutation = useMutation(
    ({ id, data }) => learnGrowService.updateResource(id, data),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('allResources')
        toast.success('Resource updated')
        resetForm()
        setShowModal(false)
      },
    }
  )

  const deleteMutation = useMutation(
    (id) => learnGrowService.deleteResource(id),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('allResources')
        toast.success('Resource deleted')
      },
    }
  )

  const resetForm = () => {
    setFormData({
      title: '',
      description: '',
      content_type: 'article',
      category: '',
      difficulty_level: 'beginner',
      is_published: true,
      is_featured: false,
      is_premium: false,
      content: '',
      video_url: '',
      audio_url: '',
      duration_minutes: null,
    })
    setEditingResource(null)
  }

  const handleSubmit = () => {
    if (editingResource) {
      updateMutation.mutate({ id: editingResource.resource_id, data: formData })
    } else {
      createMutation.mutate(formData)
    }
  }

  const handleEdit = (resource) => {
    setEditingResource(resource)
    setFormData({
      title: resource.title,
      description: resource.description,
      content_type: resource.content_type,
      category: resource.category,
      difficulty_level: resource.difficulty_level,
      is_published: resource.is_published,
      is_featured: resource.is_featured,
      is_premium: resource.is_premium,
      content: resource.content,
      video_url: resource.video_url,
      audio_url: resource.audio_url,
      duration_minutes: resource.duration_minutes,
    })
    setShowModal(true)
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-900">Content Management</h2>
        <Button onClick={() => setShowModal(true)}>
          <Plus className="h-4 w-4 mr-2" />
          Add Resource
        </Button>
      </div>

      <div className="grid grid-cols-1 gap-4">
        {resources?.resources?.map((resource) => (
          <div key={resource.resource_id} className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center space-x-2">
                  <h3 className="font-semibold text-gray-900">{resource.title}</h3>
                  {resource.is_featured && (
                    <span className="px-2 py-0.5 text-xs rounded-full bg-yellow-100 text-yellow-800">Featured</span>
                  )}
                  {resource.is_premium && (
                    <span className="px-2 py-0.5 text-xs rounded-full bg-purple-100 text-purple-800 flex items-center">
                      <Lock className="h-3 w-3 mr-1" />Premium
                    </span>
                  )}
                  {!resource.is_published && (
                    <span className="px-2 py-0.5 text-xs rounded-full bg-gray-100 text-gray-800">Draft</span>
                  )}
                </div>
                <p className="text-sm text-gray-500 mt-1">{resource.description}</p>
                <div className="flex items-center space-x-4 mt-2 text-xs text-gray-400">
                  <span>{resource.content_type}</span>
                  <span>{resource.category}</span>
                  <span>{resource.difficulty_level}</span>
                  {resource.duration_minutes && <span>{resource.duration_minutes} min</span>}
                  <span>{resource.views} views</span>
                </div>
              </div>
              <div className="flex space-x-2">
                <button
                  onClick={() => handleEdit(resource)}
                  className="p-2 text-gray-400 hover:text-primary-600 rounded-lg hover:bg-gray-100"
                >
                  <Edit2 className="h-4 w-4" />
                </button>
                <button
                  onClick={() => {
                    if (confirm('Are you sure you want to delete this resource?')) {
                      deleteMutation.mutate(resource.resource_id)
                    }
                  }}
                  className="p-2 text-gray-400 hover:text-red-600 rounded-lg hover:bg-gray-100"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
                <button className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100">
                  <Eye className="h-4 w-4" />
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title={editingResource ? 'Edit Resource' : 'Add Resource'} size="lg">
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Title</label>
            <input
              type="text"
              value={formData.title}
              onChange={(e) => setFormData({ ...formData, title: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
            <textarea
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              rows={3}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Content Type</label>
              <select
                value={formData.content_type}
                onChange={(e) => setFormData({ ...formData, content_type: e.target.value })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="article">Article</option>
                <option value="video">Video</option>
                <option value="exercise">Exercise</option>
                <option value="podcast">Podcast</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Category</label>
              <input
                type="text"
                value={formData.category}
                onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                placeholder="anxiety, stress, etc."
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Difficulty</label>
              <select
                value={formData.difficulty_level}
                onChange={(e) => setFormData({ ...formData, difficulty_level: e.target.value })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Duration (minutes)</label>
              <input
                type="number"
                value={formData.duration_minutes || ''}
                onChange={(e) => setFormData({ ...formData, duration_minutes: parseInt(e.target.value) || null })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
            </div>
          </div>

          {formData.content_type === 'article' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Content (Markdown)</label>
              <textarea
                value={formData.content}
                onChange={(e) => setFormData({ ...formData, content: e.target.value })}
                rows={8}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                placeholder="Write your article content here..."
              />
            </div>
          )}

          {formData.content_type === 'video' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Video URL</label>
              <input
                type="url"
                value={formData.video_url}
                onChange={(e) => setFormData({ ...formData, video_url: e.target.value })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                placeholder="https://youtube.com/..."
              />
            </div>
          )}

          {formData.content_type === 'podcast' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Audio URL</label>
              <input
                type="url"
                value={formData.audio_url}
                onChange={(e) => setFormData({ ...formData, audio_url: e.target.value })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                placeholder="https://..."
              />
            </div>
          )}

          <div className="flex space-x-4">
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={formData.is_published}
                onChange={(e) => setFormData({ ...formData, is_published: e.target.checked })}
                className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
              />
              <span className="ml-2 text-sm text-gray-700">Published</span>
            </label>
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={formData.is_featured}
                onChange={(e) => setFormData({ ...formData, is_featured: e.target.checked })}
                className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
              />
              <span className="ml-2 text-sm text-gray-700">Featured</span>
            </label>
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={formData.is_premium}
                onChange={(e) => setFormData({ ...formData, is_premium: e.target.checked })}
                className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
              />
              <span className="ml-2 text-sm text-gray-700">Premium</span>
            </label>
          </div>

          <div className="flex justify-end space-x-3 pt-4">
            <Button variant="outline" onClick={() => setShowModal(false)}>
              Cancel
            </Button>
            <Button onClick={handleSubmit}>
              {editingResource ? 'Update' : 'Create'}
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  )
}

export default ContentManagement