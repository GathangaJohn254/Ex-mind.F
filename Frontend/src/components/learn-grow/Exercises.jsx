import React, { useState } from 'react'
import { Play, Pause, CheckCircle, Circle, Timer, Wind, Brain, Heart } from 'lucide-react'
import Button from '../common/Button'

const Exercises = ({ exercises, onComplete }) => {
  const [activeExercise, setActiveExercise] = useState(null)
  const [isPlaying, setIsPlaying] = useState(false)
  const [completedSteps, setCompletedSteps] = useState({})

  const exerciseTypes = {
    breathing: { icon: Wind, color: 'text-blue-500', bg: 'bg-blue-50' },
    mindfulness: { icon: Brain, color: 'text-purple-500', bg: 'bg-purple-50' },
    cbt: { icon: Heart, color: 'text-pink-500', bg: 'bg-pink-50' },
  }

  const breathingExercise = {
    id: 'breathing-1',
    title: '4-7-8 Breathing Technique',
    type: 'breathing',
    duration: 120,
    steps: [
      { instruction: 'Find a comfortable seated position', duration: 5 },
      { instruction: 'Breathe in quietly through your nose for 4 seconds', duration: 4 },
      { instruction: 'Hold your breath for 7 seconds', duration: 7 },
      { instruction: 'Exhale completely through your mouth for 8 seconds', duration: 8 },
      { instruction: 'Repeat 4 times', duration: 4 },
    ],
  }

  const handleStartExercise = (exercise) => {
    setActiveExercise(exercise)
    startExercise(exercise)
  }

  const startExercise = (exercise) => {
    setIsPlaying(true)
    let stepIndex = 0
    const steps = exercise.steps

    const runStep = () => {
      if (stepIndex >= steps.length) {
        setIsPlaying(false)
        setCompletedSteps({ ...completedSteps, [exercise.id]: true })
        onComplete?.(exercise.id)
        return
      }

      const step = steps[stepIndex]
      setCompletedSteps({ ...completedSteps, [exercise.id]: stepIndex })

      setTimeout(() => {
        stepIndex++
        runStep()
      }, step.duration * 1000)
    }

    runStep()
  }

  const handleStop = () => {
    setIsPlaying(false)
    setActiveExercise(null)
  }

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {exercises?.map(exercise => {
          const TypeIcon = exerciseTypes[exercise.type]?.icon || Heart
          const isCompleted = completedSteps[exercise.id]
          return (
            <div
              key={exercise.id}
              className={`bg-white rounded-xl p-4 shadow-sm border transition-all cursor-pointer hover:shadow-md
                ${activeExercise?.id === exercise.id ? 'border-primary-500 shadow-md' : 'border-gray-100'}`}
              onClick={() => handleStartExercise(exercise)}
            >
              <div className="flex items-start justify-between">
                <div className="flex items-center space-x-3">
                  <div className={`p-2 rounded-lg ${exerciseTypes[exercise.type]?.bg} ${exerciseTypes[exercise.type]?.color}`}>
                    <TypeIcon className="h-5 w-5" />
                  </div>
                  <div>
                    <h3 className="font-semibold text-gray-900">{exercise.title}</h3>
                    <div className="flex items-center space-x-2 text-sm text-gray-500 mt-1">
                      <Timer className="h-3 w-3" />
                      <span>{exercise.duration} seconds</span>
                    </div>
                  </div>
                </div>
                {isCompleted && (
                  <CheckCircle className="h-5 w-5 text-green-500" />
                )}
              </div>
            </div>
          )
        })}
      </div>

      {/* Active Exercise Modal */}
      {activeExercise && isPlaying && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl max-w-md w-full p-6">
            <div className="text-center mb-6">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-3">
                <Wind className="h-8 w-8 text-primary-600" />
              </div>
              <h3 className="text-xl font-bold text-gray-900">{activeExercise.title}</h3>
              <p className="text-gray-500 mt-1">Follow the guided instructions</p>
            </div>

            <div className="space-y-4 mb-6">
              {activeExercise.steps.map((step, idx) => (
                <div
                  key={idx}
                  className={`flex items-center space-x-3 p-3 rounded-lg transition-colors
                    ${completedSteps[activeExercise.id] >= idx ? 'bg-green-50' : 'bg-gray-50'}`}
                >
                  {completedSteps[activeExercise.id] >= idx ? (
                    <CheckCircle className="h-5 w-5 text-green-500" />
                  ) : (
                    <Circle className="h-5 w-5 text-gray-300" />
                  )}
                  <span className={`flex-1 ${completedSteps[activeExercise.id] >= idx ? 'text-gray-700' : 'text-gray-500'}`}>
                    {step.instruction}
                  </span>
                  <span className="text-sm text-gray-400">{step.duration}s</span>
                </div>
              ))}
            </div>

            <Button variant="outline" onClick={handleStop} className="w-full">
              Stop Exercise
            </Button>
          </div>
        </div>
      )}
    </div>
  )
}

export default Exercises