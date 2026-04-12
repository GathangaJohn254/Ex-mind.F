import React, { useState } from 'react'
import { BookOpen, Video, FileText, Heart, Download, Eye, Star, Clock, Search, Filter } from 'lucide-react'
import { formatDate } from '../../utils/helpers'

const TherapeuticResourceLibrary = () => {
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedCategory, setSelectedCategory] = useState('all')

  const resources = [
    {
      id: 1,
      title: 'Understanding Anxiety',
      type: 'article',
      category: 'anxiety',
      description: 'Learn about anxiety, its symptoms, and evidence-based coping strategies.',
      duration: '15 min read',
      views: 1234,
      rating: 4.8,
      icon: FileText,
    },
    {
      id: 2,
      title: 'Guided Breathing Exercise',
      type: 'video',
      category: 'relaxation',
      description: 'A 10-minute guided breathing exercise to reduce stress and anxiety.',
      duration: '10 min',
      views: 856,
      rating: 4.9,
      icon: Video,
    },
    {
      id: 3,
      title: 'CBT Thought Record Worksheet',
      type: 'exercise',
      category: 'cbt',
      description: 'Downloadable worksheet to practice cognitive restructuring.',
      duration: '20 min',
      views: 567,
      rating: 4.7,
      icon: BookOpen,
    },
    {
      id: 4,
      title: 'Mindfulness Meditation',
      type: 'audio',
      category: 'mindfulness',
      description: 'A guided meditation for cultivating present-moment awareness.',
      duration: '12 min',
      views: 2341,
      rating: 4.9,
      icon: Heart,
    },
    {
      id: 5,
      title: 'Managing Stress at Work',
      type: 'article',
      category: 'stress',
      description: 'Practical strategies for handling workplace stress.',
      duration: '20 min read',
      views: 987,
      rating: 4.6,
      icon: FileText,
    },
  ]

  const categories = [
    { id: 'all', label: 'All' },
    { id: 'anxiety', label: 'Anxiety' },
    { id: 'depression', label: 'Depression' },
    { id: 'stress', label: 'Stress' },
    { id: 'mindfulness', label: 'Mindfulness' },
    { id: 'cbt', label: 'CBT' },
    { id: 'relaxation', label: 'Relaxation' },
  ]

  const filteredResources = resources.filter(resource => {
    const matchesSearch = resource.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
                          resource.description.toLowerCase().includes(searchQuery.toLowerCase())
    const matchesCategory = selectedCategory === 'all' || resource.category === selectedCategory
    return matchesSearch && matchesCategory
  })

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap gap-4">
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search resources..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>
        <select
          value={selectedCategory}
          onChange={(e) => setSelectedCategory(e.target.value)}
          className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
        >
          {categories.map(cat => (
            <option key={cat.id} value={cat.id}>{cat.label}</option>
          ))}
        </select>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {filteredResources.map(resource => {
          const Icon = resource.icon
          return (
            <div key={resource.id} className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 hover:shadow-md transition-all">
              <div className="flex items-start space-x-3">
                <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center">
                  <Icon className="h-5 w-5 text-primary-600" />
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold text-gray-900">{resource.title}</h3>
                  <p className="text-sm text-gray-600 mt-1">{resource.description}</p>
                  <div className="flex items-center space-x-4 mt-2 text-xs text-gray-500">
                    <span className="flex items-center">
                      <Clock className="h-3 w-3 mr-1" />
                      {resource.duration}
                    </span>
                    <span className="flex items-center">
                      <Eye className="h-3 w-3 mr-1" />
                      {resource.views}
                    </span>
                    <span className="flex items-center">
                      <Star className="h-3 w-3 mr-1 text-yellow-500" />
                      {resource.rating}
                    </span>
                  </div>
                </div>
                <button className="p-2 text-gray-400 hover:text-primary-600 rounded-lg hover:bg-gray-100">
                  <Download className="h-4 w-4" />
                </button>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}

export default TherapeuticResourceLibrary