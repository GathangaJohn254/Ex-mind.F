import React, { useState } from 'react'
import { useQuery } from 'react-query'
import { learnGrowService } from '../../services/learn-grow'
import { BookOpen, Video, Brain, Heart, Search, Filter, Grid, List, TrendingUp } from 'lucide-react'
import ResourceLibrary from './ResourceLibrary'
import VideoLibrary from './VideoLibrary'
import Exercises from './Exercises'
import LearningPath from './LearningPath'
import LoadingSpinner from '../common/LoadingSpinner'

const LearnGrowPage = () => {
  const [activeTab, setActiveTab] = useState('library')
  const [viewMode, setViewMode] = useState('grid')
  const [filters, setFilters] = useState({
    category: '',
    difficulty: '',
    type: '',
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

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Learn & Grow</h1>
        <p className="text-gray-600 mt-1">Discover resources to support your mental wellness journey</p>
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
                className="pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 w-64"
                onChange={(e) => setFilters({ ...filters, search: e.target.value })}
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
      {isLoading ? (
        <div className="flex justify-center py-12">
          <LoadingSpinner size="lg" />
        </div>
      ) : (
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
      )}
    </div>
  )
}

export default LearnGrowPage