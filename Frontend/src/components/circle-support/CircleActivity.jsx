import React from 'react'
import { Activity, Heart, Smile, BookOpen, Calendar } from 'lucide-react'
import { formatRelativeTime } from '../../utils/helpers'

const CircleActivity = ({ activities, isLoading }) => {
  const getActivityIcon = (type) => {
    switch(type) {
      case 'checkin': return <Heart className="h-4 w-4 text-green-500" />
      case 'mood': return <Smile className="h-4 w-4 text-yellow-500" />
      case 'journal': return <BookOpen className="h-4 w-4 text-blue-500" />
      default: return <Activity className="h-4 w-4 text-gray-500" />
    }
  }

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
        <div className="animate-pulse space-y-3">
          <div className="h-4 bg-gray-200 rounded w-1/3"></div>
          <div className="h-12 bg-gray-200 rounded"></div>
          <div className="h-12 bg-gray-200 rounded"></div>
        </div>
      </div>
    )
  }

  if (!activities?.length) {
    return (
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100 text-center">
        <Activity className="h-12 w-12 text-gray-300 mx-auto mb-3" />
        <p className="text-gray-500">No recent activity from your circle</p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
      <h3 className="font-semibold text-gray-900 mb-3 flex items-center">
        <Activity className="h-4 w-4 mr-2 text-gray-500" />
        Circle Activity
      </h3>
      <div className="space-y-3">
        {activities.slice(0, 10).map((activity, idx) => (
          <div key={idx} className="flex items-start space-x-3 p-2 hover:bg-gray-50 rounded-lg transition-colors">
            <div className="flex-shrink-0 mt-0.5">
              {getActivityIcon(activity.type)}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm text-gray-900">
                <span className="font-medium">{activity.member_name}</span>
                {' '}
                {activity.description}
              </p>
              {activity.details && (
                <p className="text-xs text-gray-500 mt-0.5">{activity.details}</p>
              )}
            </div>
            <div className="text-xs text-gray-400 flex-shrink-0">
              {formatRelativeTime(activity.timestamp)}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default CircleActivity