import React, { useState } from 'react'
import { useQuery } from 'react-query'
import { learnGrowService } from '../services/learn-grow'
import { BookOpen, Video, Brain, Heart, Search, Filter, Grid, List, TrendingUp, Clock, Star, Eye } from 'lucide-react'
import ResourceLibrary from '../components/learn-grow/ResourceLibrary'
import VideoLibrary from '../components/learn-grow/VideoLibrary'
import Exercises from '../components/learn-grow/Exercises'
import LearningPath from '../components/learn-grow/LearningPath'
import LoadingSpinner from '../components/common/LoadingSpinner'

const LearnGrowPage = () => {
  const [activeTab, setActiveTab] = useState('library')
  const [viewMode, setViewMode] = useState('grid')
  const [filters, setFilters] = useState({
    category: '',
    difficulty: '',
    type: '',
    search: '',
  })

  const { data: resources, isLoading } = useQuery(
    ['learningResources', filters],
    () => learnGrowService.getResources(filters),
    { staleTime: 5 * 60 * 1000 }
  )

  const tabs = [
    { id: 'library', label: 'Resource Library', icon: BookOpen },
    { id: 'videos', label: 'Videos', icon: Video },
    { id: 'exercises', label: 'Exercises', icon: Brain },
    { id: 'path', label: 'Learning Path', icon: TrendingUp },
  ]

  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Learn & Grow</h1>
        <p className="text-gray-600 mt-1">Discover resources to support your mental wellness journey</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Total Resources</p>
              <p className="text-2xl font-bold text-gray-900">{resources?.total || 0}</p>
            </div>
            <BookOpen className="h-8 w-8 text-primary-600" />
          </div>
        </div>
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Hours of Content</p>
              <p className="text-2xl font-bold text-gray-900">24+</p>
            </div>
            <Clock className="h-8 w-8 text-green-500" />
          </div>
        </div>
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Avg Rating</p>
              <p className="text-2xl font-bold text-gray-900">4.8</p>
            </div>
            <Star className="h-8 w-8 text-yellow-500" />
          </div>
        </div>
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Views</p>
              <p className="text-2xl font-bold text-gray-900">12.3K</p>
            </div>
            <Eye className="h-8 w-8 text-blue-500" />
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex space-x-2 border-b border-gray-200">
        {tabs.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center px-4 py-2 text-sm font-medium transition-colors ${
              activeTab === tab.id
                ? 'text-primary-600 border-b-2 border-primary-600'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            <tab.icon className="h-4 w-4 mr-2" />
            {tab.label}
          </button>
        ))}
      </div>

      {/* Filters for Library */}
      {activeTab === 'library' && (
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center space-x-2">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
              <input
                type="text"
                placeholder="Search resources..."
                value={filters.search}
                onChange={(e) => setFilters({ ...filters, search: e.target.value })}
                className="pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 w-64"
              />
            </div>
            <select
              value={filters.category}
              onChange={(e) => setFilters({ ...filters, category: e.target.value })}
              className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <option value="">All Categories</option>
              <option value="anxiety">Anxiety</option>
              <option value="depression">Depression</option>
              <option value="stress">Stress</option>
              <option value="mindfulness">Mindfulness</option>
              <option value="cbt">CBT</option>
            </select>
            <select
              value={filters.difficulty}
              onChange={(e) => setFilters({ ...filters, difficulty: e.target.value })}
              className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <option value="">All Levels</option>
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>
          </div>
          <div className="flex space-x-2">
            <button
              onClick={() => setViewMode('grid')}
              className={`p-2 rounded-lg transition-colors ${
                viewMode === 'grid' ? 'bg-primary-100 text-primary-600' : 'text-gray-400 hover:text-gray-600'
              }`}
            >
              <Grid className="h-5 w-5" />
            </button>
            <button
              onClick={() => setViewMode('list')}
              className={`p-2 rounded-lg transition-colors ${
                viewMode === 'list' ? 'bg-primary-100 text-primary-600' : 'text-gray-400 hover:text-gray-600'
              }`}
            >
              <List className="h-5 w-5" />
            </button>
          </div>
        </div>
      )}

      {/* Content */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        {activeTab === 'library' && (
          <ResourceLibrary resources={resources?.resources} viewMode={viewMode} />
        )}
        {activeTab === 'videos' && (
          <VideoLibrary videos={resources?.resources?.filter(r => r.content_type === 'video')} />
        )}
        {activeTab === 'exercises' && (
          <Exercises exercises={resources?.resources?.filter(r => r.content_type === 'exercise')} />
        )}
        {activeTab === 'path' && (
          <LearningPath />
        )}
      </div>
    </div>
  )
}

export default LearnGrowPage