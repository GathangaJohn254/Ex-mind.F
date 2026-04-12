import React, { useState } from 'react'
import { Brain, FileText, PenTool, CheckCircle, Circle, ChevronRight, ChevronDown } from 'lucide-react'
import Button from '../common/Button'

const CBTExercises = () => {
  const [expandedExercise, setExpandedExercise] = useState(null)
  const [completedSteps, setCompletedSteps] = useState({})

  const exercises = [
    {
      id: 'thought-record',
      title: 'Thought Record',
      description: 'Identify and challenge negative automatic thoughts',
      icon: FileText,
      steps: [
        { instruction: 'What was the situation?', placeholder: 'Describe what happened...' },
        { instruction: 'What thoughts went through your mind?', placeholder: 'Write down your automatic thoughts...' },
        { instruction: 'What emotions did you feel?', placeholder: 'Rate each emotion 1-10...' },
        { instruction: 'What evidence supports this thought?', placeholder: 'List facts that support the thought...' },
        { instruction: 'What evidence contradicts this thought?', placeholder: 'List facts that challenge the thought...' },
        { instruction: 'What is a more balanced thought?', placeholder: 'Write a more realistic perspective...' },
        { instruction: 'How do you feel now?', placeholder: 'Rate your emotions again...' },
      ],
    },
    {
      id: 'cognitive-restructuring',
      title: 'Cognitive Restructuring',
      description: 'Replace unhelpful thinking patterns',
      icon: Brain,
      steps: [
        { instruction: 'Identify the unhelpful thought', placeholder: 'What thought is causing distress?' },
        { instruction: 'Identify the thinking trap', placeholder: 'Catastrophizing? All-or-nothing? Mind reading?' },
        { instruction: 'Challenge the thought', placeholder: 'Is this thought realistic? What would you tell a friend?' },
        { instruction: 'Generate alternative thoughts', placeholder: 'What are more balanced ways to think about this?' },
      ],
    },
    {
      id: 'behavioral-activation',
      title: 'Behavioral Activation',
      description: 'Schedule activities to improve mood',
      icon: PenTool,
      steps: [
        { instruction: 'Rate your current mood', placeholder: '1-10, how are you feeling?' },
        { instruction: 'List activities you used to enjoy', placeholder: 'What did you like to do before?' },
        { instruction: 'Choose one small activity to try', placeholder: 'Pick something doable today' },
        { instruction: 'Schedule it', placeholder: 'When will you do this?' },
        { instruction: 'After completing, rate your mood again', placeholder: 'Did your mood change?' },
      ],
    },
  ]

  const toggleStep = (exerciseId, stepIndex) => {
    const key = `${exerciseId}-${stepIndex}`
    setCompletedSteps(prev => ({
      ...prev,
      [key]: !prev[key]
    }))
  }

  const isExerciseComplete = (exerciseId, totalSteps) => {
    let completed = 0
    for (let i = 0; i < totalSteps; i++) {
      if (completedSteps[`${exerciseId}-${i}`]) completed++
    }
    return completed === totalSteps
  }

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 gap-4">
        {exercises.map(exercise => {
          const isComplete = isExerciseComplete(exercise.id, exercise.steps.length)
          const completedCount = Object.keys(completedSteps).filter(key => key.startsWith(exercise.id)).length
          
          return (
            <div key={exercise.id} className="bg-white rounded-xl border border-gray-100 overflow-hidden">
              <button
                onClick={() => setExpandedExercise(expandedExercise === exercise.id ? null : exercise.id)}
                className="w-full p-4 text-left hover:bg-gray-50 transition-colors"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center">
                      <exercise.icon className="h-5 w-5 text-primary-600" />
                    </div>
                    <div>
                      <h3 className="font-semibold text-gray-900">{exercise.title}</h3>
                      <p className="text-sm text-gray-500">{exercise.description}</p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-3">
                    <div className="text-sm text-gray-500">
                      {completedCount}/{exercise.steps.length} steps
                    </div>
                    {expandedExercise === exercise.id ? (
                      <ChevronDown className="h-5 w-5 text-gray-400" />
                    ) : (
                      <ChevronRight className="h-5 w-5 text-gray-400" />
                    )}
                  </div>
                </div>
              </button>

              {expandedExercise === exercise.id && (
                <div className="p-4 pt-0 border-t border-gray-100 space-y-4">
                  {exercise.steps.map((step, idx) => {
                    const stepKey = `${exercise.id}-${idx}`
                    const isCompleted = completedSteps[stepKey]
                    
                    return (
                      <div key={idx} className="space-y-2">
                        <div className="flex items-start space-x-3">
                          <button
                            onClick={() => toggleStep(exercise.id, idx)}
                            className="mt-0.5"
                          >
                            {isCompleted ? (
                              <CheckCircle className="h-5 w-5 text-green-500" />
                            ) : (
                              <Circle className="h-5 w-5 text-gray-300" />
                            )}
                          </button>
                          <div className="flex-1">
                            <p className={`font-medium text-gray-900 ${isCompleted ? 'line-through text-gray-400' : ''}`}>
                              {step.instruction}
                            </p>
                            {!isCompleted && (
                              <textarea
                                placeholder={step.placeholder}
                                rows={2}
                                className="mt-2 w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                              />
                            )}
                          </div>
                        </div>
                      </div>
                    )
                  })}
                  
                  <div className="pt-4 border-t border-gray-100">
                    {isComplete ? (
                      <div className="bg-green-50 rounded-lg p-3 text-center">
                        <CheckCircle className="h-5 w-5 text-green-600 mx-auto mb-1" />
                        <p className="text-sm text-green-800">Great job! You've completed this exercise.</p>
                      </div>
                    ) : (
                      <Button variant="outline" className="w-full">
                        Save Progress
                      </Button>
                    )}
                  </div>
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}

export default CBTExercises