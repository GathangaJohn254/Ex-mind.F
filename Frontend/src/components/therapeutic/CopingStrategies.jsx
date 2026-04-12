import React, { useState } from 'react'
import { Heart, Wind, Brain, Music, Book, Users, Coffee, Sun, Moon, Activity, Plus, Check, X } from 'lucide-react'
import Button from '../common/Button'

const CopingStrategies = () => {
  const [strategies, setStrategies] = useState([
    { id: 1, name: 'Deep Breathing', category: 'relaxation', icon: Wind, completed: false },
    { id: 2, name: 'Mindfulness Meditation', category: 'mindfulness', icon: Brain, completed: false },
    { id: 3, name: 'Listen to Music', category: 'distraction', icon: Music, completed: false },
    { id: 4, name: 'Read a Book', category: 'distraction', icon: Book, completed: false },
    { id: 5, name: 'Call a Friend', category: 'social', icon: Users, completed: false },
    { id: 6, name: 'Take a Walk', category: 'physical', icon: Activity, completed: false },
    { id: 7, name: 'Drink Tea', category: 'self-care', icon: Coffee, completed: false },
    { id: 8, name: 'Get Sunlight', category: 'physical', icon: Sun, completed: false },
  ])
  
  const [showAddForm, setShowAddForm] = useState(false)
  const [newStrategy, setNewStrategy] = useState({ name: '', category: 'relaxation' })

  const categories = [
    { id: 'relaxation', label: 'Relaxation', icon: Wind },
    { id: 'mindfulness', label: 'Mindfulness', icon: Brain },
    { id: 'distraction', label: 'Distraction', icon: Music },
    { id: 'social', label: 'Social', icon: Users },
    { id: 'physical', label: 'Physical', icon: Activity },
    { id: 'self-care', label: 'Self-Care', icon: Heart },
  ]

  const toggleStrategy = (id) => {
    setStrategies(strategies.map(s => 
      s.id === id ? { ...s, completed: !s.completed } : s
    ))
  }

  const addStrategy = () => {
    if (newStrategy.name.trim()) {
      setStrategies([
        ...strategies,
        {
          id: Date.now(),
          name: newStrategy.name,
          category: newStrategy.category,
          icon: categories.find(c => c.id === newStrategy.category)?.icon || Heart,
          completed: false,
        }
      ])
      setNewStrategy({ name: '', category: 'relaxation' })
      setShowAddForm(false)
    }
  }

  const groupedStrategies = strategies.reduce((acc, strategy) => {
    if (!acc[strategy.category]) acc[strategy.category] = []
    acc[strategy.category].push(strategy)
    return acc
  }, {})

  const completedCount = strategies.filter(s => s.completed).length
  const totalCount = strategies.length

  return (
    <div className="space-y-6">
      <div className="bg-gradient-to-r from-green-500 to-teal-500 rounded-xl p-4 text-white">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-semibold">Your Coping Toolkit</h3>
            <p className="text-sm opacity-90 mt-1">
              {completedCount} of {totalCount} strategies used
            </p>
          </div>
          <div className="text-2xl font-bold">{Math.round((completedCount / totalCount) * 100)}%</div>
        </div>
        <div className="mt-2 h-2 bg-white/30 rounded-full overflow-hidden">
          <div
            className="h-full bg-white rounded-full transition-all"
            style={{ width: `${(completedCount / totalCount) * 100}%` }}
          />
        </div>
      </div>

      <div className="flex justify-end">
        <Button onClick={() => setShowAddForm(true)} size="sm">
          <Plus className="h-4 w-4 mr-1" />
          Add Strategy
        </Button>
      </div>

      {showAddForm && (
        <div className="bg-gray-50 rounded-xl p-4 border border-gray-200">
          <div className="flex items-center justify-between mb-3">
            <h4 className="font-medium text-gray-900">Add New Coping Strategy</h4>
            <button onClick={() => setShowAddForm(false)} className="text-gray-400 hover:text-gray-600">
              <X className="h-4 w-4" />
            </button>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <input
              type="text"
              value={newStrategy.name}
              onChange={(e) => setNewStrategy({ ...newStrategy, name: e.target.value })}
              placeholder="Strategy name"
              className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
            <select
              value={newStrategy.category}
              onChange={(e) => setNewStrategy({ ...newStrategy, category: e.target.value })}
              className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              {categories.map(cat => (
                <option key={cat.id} value={cat.id}>{cat.label}</option>
              ))}
            </select>
          </div>
          <Button onClick={addStrategy} className="mt-3 w-full" size="sm">
            Add Strategy
          </Button>
        </div>
      )}

      {categories.map(category => {
        const categoryStrategies = groupedStrategies[category.id] || []
        if (categoryStrategies.length === 0) return null
        
        const CategoryIcon = category.icon
        
        return (
          <div key={category.id} className="border border-gray-200 rounded-xl p-4">
            <div className="flex items-center space-x-2 mb-3">
              <CategoryIcon className="h-5 w-5 text-gray-500" />
              <h4 className="font-medium text-gray-900">{category.label}</h4>
              <span className="text-xs text-gray-400">
                {categoryStrategies.filter(s => s.completed).length}/{categoryStrategies.length}
              </span>
            </div>
            <div className="flex flex-wrap gap-2">
              {categoryStrategies.map(strategy => {
                const IconComponent = strategy.icon
                return (
                  <button
                    key={strategy.id}
                    onClick={() => toggleStrategy(strategy.id)}
                    className={`flex items-center space-x-2 px-3 py-2 rounded-full transition-all ${
                      strategy.completed
                        ? 'bg-green-100 text-green-800'
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    }`}
                  >
                    <IconComponent className="h-4 w-4" />
                    <span className="text-sm">{strategy.name}</span>
                    {strategy.completed && <Check className="h-3 w-3" />}
                  </button>
                )
              })}
            </div>
          </div>
        )
      })}

      <div className="bg-blue-50 rounded-xl p-4">
        <h4 className="font-medium text-blue-800 mb-2">💡 Tip</h4>
        <p className="text-sm text-blue-700">
          Different strategies work for different situations. Try a few to see what helps you best!
        </p>
      </div>
    </div>
  )
}

export default CopingStrategies