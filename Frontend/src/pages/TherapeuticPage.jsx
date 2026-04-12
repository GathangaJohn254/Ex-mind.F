import React, { useState } from 'react'
import { Brain, Heart, Wind, BookOpen, PenTool, Users, Music, Coffee, Sun, Moon, Activity, CheckCircle, Circle, ChevronRight, ChevronDown, Plus, X } from 'lucide-react'
import CBTExercises from '../components/therapeutic/CBTExercises'
import CopingStrategies from '../components/therapeutic/CopingStrategies'
import TherapeuticResourceLibrary from '../components/therapeutic/ResourceLibrary'
import Button from '../components/common/Button'

const TherapeuticPage = () => {
  const [activeTab, setActiveTab] = useState('cbt')

  const tabs = [
    { id: 'cbt', label: 'CBT Exercises', icon: Brain },
    { id: 'coping', label: 'Coping Strategies', icon: Heart },
    { id: 'resources', label: 'Resource Library', icon: BookOpen },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Therapeutic Tools</h1>
        <p className="text-gray-600 mt-1">Evidence-based exercises and strategies for mental wellness</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-gradient-to-r from-blue-500 to-cyan-500 rounded-xl p-4 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm opacity-90">CBT Exercises</p>
              <p className="text-2xl font-bold">12</p>
            </div>
            <Brain className="h-8 w-8 opacity-80" />
          </div>
        </div>
        <div className="bg-gradient-to-r from-pink-500 to-rose-500 rounded-xl p-4 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm opacity-90">Coping Strategies</p>
              <p className="text-2xl font-bold">24</p>
            </div>
            <Heart className="h-8 w-8 opacity-80" />
          </div>
        </div>
        <div className="bg-gradient-to-r from-green-500 to-emerald-500 rounded-xl p-4 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm opacity-90">Resources</p>
              <p className="text-2xl font-bold">36</p>
            </div>
            <BookOpen className="h-8 w-8 opacity-80" />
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

      {/* Content */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        {activeTab === 'cbt' && <CBTExercises />}
        {activeTab === 'coping' && <CopingStrategies />}
        {activeTab === 'resources' && <TherapeuticResourceLibrary />}
      </div>

      {/* Daily Practice Tip */}
      <div className="bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl p-4 text-white">
        <div className="flex items-start space-x-3">
          <Wind className="h-6 w-6 flex-shrink-0 mt-0.5" />
          <div>
            <h3 className="font-semibold">Daily Practice Tip</h3>
            <p className="text-sm opacity-90 mt-1">
              Try the 4-7-8 breathing technique: Inhale for 4 seconds, hold for 7 seconds, exhale for 8 seconds. 
              Repeat 4 times to activate your parasympathetic nervous system.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default TherapeuticPage