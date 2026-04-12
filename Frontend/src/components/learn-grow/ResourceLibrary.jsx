import React, { useState } from 'react'
import { BookOpen, Clock, Heart, Bookmark, Star, Eye, TrendingUp } from 'lucide-react'
import { formatDate } from '../../utils/helpers'

const ResourceLibrary = ({ resources, viewMode = 'grid' }) => {
  const [selectedResource, setSelectedResource] = useState(null)

  const getCategoryColor = (category) => {
    const colors = {
      anxiety: 'bg-blue-100 text-blue-800',
      depression: 'bg-purple-100 text-purple-800',
      stress: 'bg-orange-100 text-orange-800',
      mindfulness: 'bg-green-100 text-green-800',
      cbt: 'bg-pink-100 text-pink-800',
      resilience: 'bg-teal-100 text-teal-800',
    }
    return colors[category] || 'bg-gray-100 text-gray-800'
  }

  const ResourceCard = ({ resource }) => (
    <div
      className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 hover:shadow-md transition-all cursor-pointer"
      onClick={() => setSelectedResource(resource)}
    >
      <div className="flex items-start justify-between mb-3">
        <div className={`px-2 py-1 text-xs rounded-full ${getCategoryColor(resource.category)}`}>
          {resource.category}
        </div>
        <button
          onClick={(e) => { e.stopPropagation(); /* Bookmark logic */ }}
          className="text-gray-400 hover:text-primary-600"
        >
          <Bookmark className="h-4 w-4" />
        </button>
      </div>
      <h3 className="font-semibold text-gray-900 mb-1 line-clamp-2">{resource.title}</h3>
      <p className="text-sm text-gray-600 line-clamp-2 mb-3">{resource.description}</p>
      <div className="flex items-center justify-between text-xs text-gray-500">
        <div className="flex items-center space-x-2">
          <Clock className="h-3 w-3" />
          <span>{resource.duration_minutes || '15'} min</span>
        </div>
        <div className="flex items-center space-x-2">
          <Eye className="h-3 w-3" />
          <span>{resource.views || 0}</span>
        </div>
        <div className="flex items-center space-x-1">
          <Star className="h-3 w-3 text-yellow-500" />
          <span>{resource.average_rating || 0}</span>
        </div>
      </div>
    </div>
  )

  const ResourceListItem = ({ resource }) => (
    <div
      className="flex items-center justify-between p-4 bg-white rounded-xl border border-gray-100 hover:shadow-md transition-all cursor-pointer"
      onClick={() => setSelectedResource(resource)}
    >
      <div className="flex-1">
        <div className="flex items-center space-x-2 mb-1">
          <h3 className="font-semibold text-gray-900">{resource.title}</h3>
          <span className={`px-2 py-0.5 text-xs rounded-full ${getCategoryColor(resource.category)}`}>
            {resource.category}
          </span>
        </div>
        <p className="text-sm text-gray-600 line-clamp-1">{resource.description}</p>
        <div className="flex items-center space-x-4 mt-2 text-xs text-gray-500">
          <span>{resource.duration_minutes || '15'} min read</span>
          <span>{resource.views || 0} views</span>
          <span>⭐ {resource.average_rating || 0}</span>
        </div>
      </div>
      <ChevronRight className="h-5 w-5 text-gray-400" />
    </div>
  )

  if (!resources?.length) {
    return (
      <div className="text-center py-12">
        <BookOpen className="h-12 w-12 text-gray-300 mx-auto mb-3" />
        <p className="text-gray-500">No resources found</p>
      </div>
    )
  }

  return (
    <>
      <div className={viewMode === 'grid' 
        ? "grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"
        : "space-y-3"
      }>
        {resources.map(resource => (
          viewMode === 'grid' 
            ? <ResourceCard key={resource.resource_id} resource={resource} />
            : <ResourceListItem key={resource.resource_id} resource={resource} />
        ))}
      </div>

      {/* Resource Modal */}
      {selectedResource && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <div className="sticky top-0 bg-white border-b border-gray-200 p-4 flex items-center justify-between">
              <h2 className="text-xl font-bold text-gray-900">{selectedResource.title}</h2>
              <button
                onClick={() => setSelectedResource(null)}
                className="p-2 hover:bg-gray-100 rounded-lg"
              >
                ×
              </button>
            </div>
            <div className="p-6">
              <div className="flex items-center space-x-2 mb-4">
                <span className={`px-2 py-1 text-xs rounded-full ${getCategoryColor(selectedResource.category)}`}>
                  {selectedResource.category}
                </span>
                <span className="text-sm text-gray-500">{selectedResource.duration_minutes} min read</span>
              </div>
              <div className="prose prose-sm max-w-none">
                <p>{selectedResource.description}</p>
                {selectedResource.content && (
                  <div className="mt-4">
                    <h3>Content</h3>
                    <p>{selectedResource.content}</p>
                  </div>
                )}
              </div>
              <div className="mt-6 flex justify-end">
                <Button onClick={() => setSelectedResource(null)}>
                  Close
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  )
}

export default ResourceLibrary