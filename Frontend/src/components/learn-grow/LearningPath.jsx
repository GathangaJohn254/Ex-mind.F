import React, { useState } from 'react'
import { CheckCircle, Circle, Lock, ChevronRight, Award, Sparkles, TrendingUp } from 'lucide-react'
import Button from '../common/Button'

const LearningPath = () => {
  const [currentPath, setCurrentPath] = useState('beginner')

  const paths = {
    beginner: {
      title: 'Foundation of Mental Wellness',
      description: 'Start your journey with essential knowledge and basic coping skills',
      progress: 40,
      modules: [
        { id: 1, title: 'Understanding Mental Health', completed: true, locked: false, duration: '15 min' },
        { id: 2, title: 'Introduction to Mindfulness', completed: true, locked: false, duration: '20 min' },
        { id: 3, title: 'Basic Coping Strategies', completed: false, locked: false, duration: '25 min' },
        { id: 4, title: 'Building Healthy Habits', completed: false, locked: false, duration: '30 min' },
        { id: 5, title: 'Recognizing Warning Signs', completed: false, locked: false, duration: '20 min' },
      ],
    },
    intermediate: {
      title: 'Deepening Your Practice',
      description: 'Build on foundational skills with advanced techniques',
      progress: 15,
      modules: [
        { id: 1, title: 'Advanced Mindfulness Techniques', completed: false, locked: true, duration: '30 min' },
        { id: 2, title: 'Cognitive Behavioral Therapy Basics', completed: false, locked: true, duration: '45 min' },
        { id: 3, title: 'Emotional Regulation Skills', completed: false, locked: true, duration: '35 min' },
        { id: 4, title: 'Building Resilience', completed: false, locked: true, duration: '40 min' },
        { id: 5, title: 'Communication Skills', completed: false, locked: true, duration: '30 min' },
      ],
    },
    advanced: {
      title: 'Mastering Your Mental Wellness',
      description: 'Expert-level knowledge and advanced therapeutic techniques',
      progress: 0,
      modules: [
        { id: 1, title: 'Advanced CBT Techniques', completed: false, locked: true, duration: '45 min' },
        { id: 2, title: 'Trauma-Informed Care', completed: false, locked: true, duration: '50 min' },
        { id: 3, title: 'Supporting Others', completed: false, locked: true, duration: '40 min' },
        { id: 4, title: 'Crisis Intervention Skills', completed: false, locked: true, duration: '55 min' },
        { id: 5, title: 'Creating Your Wellness Plan', completed: false, locked: true, duration: '35 min' },
      ],
    },
  }

  const current = paths[currentPath]

  return (
    <div className="space-y-6">
      {/* Path Selector */}
      <div className="flex space-x-2">
        {Object.keys(paths).map(path => (
          <button
            key={path}
            onClick={() => setCurrentPath(path)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              currentPath === path
                ? 'bg-primary-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            {paths[path].title}
          </button>
        ))}
      </div>

      {/* Path Header */}
      <div className="bg-gradient-to-r from-primary-500 to-secondary-500 rounded-xl p-6 text-white">
        <div className="flex items-start justify-between">
          <div>
            <h2 className="text-xl font-bold">{current.title}</h2>
            <p className="text-white/80 mt-1">{current.description}</p>
          </div>
          <Award className="h-12 w-12 opacity-80" />
        </div>
        <div className="mt-4">
          <div className="flex items-center justify-between text-sm mb-1">
            <span>Overall Progress</span>
            <span>{current.progress}%</span>
          </div>
          <div className="h-2 bg-white/30 rounded-full overflow-hidden">
            <div
              className="h-full bg-white rounded-full transition-all"
              style={{ width: `${current.progress}%` }}
            />
          </div>
        </div>
      </div>

      {/* Modules */}
      <div className="space-y-3">
        {current.modules.map((module, index) => (
          <div
            key={module.id}
            className={`bg-white rounded-xl p-4 border transition-all ${
              !module.locked ? 'border-gray-100 hover:shadow-md' : 'border-gray-100 opacity-75'
            }`}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <div className="flex-shrink-0">
                  {module.completed ? (
                    <CheckCircle className="h-6 w-6 text-green-500" />
                  ) : module.locked ? (
                    <Lock className="h-6 w-6 text-gray-400" />
                  ) : (
                    <Circle className="h-6 w-6 text-gray-300" />
                  )}
                </div>
                <div>
                  <div className="flex items-center space-x-2">
                    <h3 className="font-semibold text-gray-900">{module.title}</h3>
                    <span className="text-xs text-gray-400">{module.duration}</span>
                  </div>
                  <p className="text-sm text-gray-500 mt-1">
                    {index + 1} of {current.modules.length} • {module.completed ? 'Completed' : 'In Progress'}
                  </p>
                </div>
              </div>
              {!module.completed && !module.locked && (
                <Button size="sm">
                  Start
                  <ChevronRight className="h-4 w-4 ml-1" />
                </Button>
              )}
              {module.completed && (
                <span className="text-sm text-green-600">Completed ✓</span>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Completion Reward */}
      {current.progress === 100 && (
        <div className="bg-gradient-to-r from-yellow-500 to-orange-500 rounded-xl p-4 text-white text-center">
          <Sparkles className="h-8 w-8 mx-auto mb-2" />
          <p className="font-semibold">Congratulations! You've completed the {current.title} path!</p>
          <p className="text-sm opacity-90 mt-1">Unlock the next level to continue your journey</p>
          <Button
            variant="outline"
            className="mt-3 bg-white/20 text-white border-white/30 hover:bg-white/30"
          >
            Continue to Intermediate
          </Button>
        </div>
      )}
    </div>
  )
}

export default LearningPath