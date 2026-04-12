import React from 'react'
import { Link } from 'react-router-dom'
import { Lightbulb, Heart, Brain, Wind, BookOpen } from 'lucide-react'

const Recommendations = ({ recommendations, isLoading }) => {
  const getIcon = (type) => {
    switch(type) {
      case 'exercise': return <Heart className="h-4 w-4 text-pink-500" />
      case 'article': return <BookOpen className="h-4 w-4 text-blue-500" />
      case 'meditation': return <Wind className="h-4 w-4 text-green-500" />
      default: return <Lightbulb className="h-4 w-4 text-yellow-500" />
    }
  }

  const defaultRecommendations = [
    { type: 'exercise', title: 'Deep Breathing Exercise', description: 'Calm your mind in 5 minutes', link: '/therapeutic' },
    { type: 'meditation', title: 'Mindfulness Meditation', description: 'Practice present moment awareness', link: '/therapeutic' },
    { type: 'article', title: 'Understanding Anxiety', description: 'Learn about anxiety and coping strategies', link: '/learn-grow' },
  ]

  const items = recommendations || defaultRecommendations

  return (
    <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
      <div className="flex items-center space-x-2 mb-3">
        <Lightbulb className="h-5 w-5 text-yellow-500" />
        <h3 className="font-semibold text-gray-900">Recommended for You</h3>
      </div>

      <div className="space-y-3">
        {items.map((item, index) => (
          <Link
            key={index}
            to={item.link}
            className="flex items-start space-x-3 p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
          >
            <div className="flex-shrink-0 mt-0.5">{getIcon(item.type)}</div>
            <div>
              <p className="font-medium text-gray-900 text-sm">{item.title}</p>
              <p className="text-xs text-gray-500 mt-0.5">{item.description}</p>
            </div>
          </Link>
        ))}
      </div>

      <div className="mt-3 pt-3 border-t border-gray-100">
        <Link to="/learn-grow" className="text-xs text-primary-600 hover:text-primary-700">
          View more resources →
        </Link>
      </div>
    </div>
  )
}

export default Recommendations