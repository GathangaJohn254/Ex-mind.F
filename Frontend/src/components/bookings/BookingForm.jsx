import React, { useState } from 'react'
import { SESSION_TYPES, SESSION_MODES } from '../../utils/constants'
import Button from '../common/Button'

const BookingForm = ({ onSubmit, isSubmitting, availableSlots = [] }) => {
  const [formData, setFormData] = useState({
    session_type: 'initial',
    session_mode: 'voice',
    duration_minutes: 30,
    scheduled_start: '',
    topics: [],
  })
  const [topicInput, setTopicInput] = useState('')
  const [errors, setErrors] = useState({})

  const validateForm = () => {
    const newErrors = {}
    if (!formData.scheduled_start) newErrors.scheduled_start = 'Please select a time slot'
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!validateForm()) return
    onSubmit(formData)
  }

  const addTopic = () => {
    if (topicInput.trim() && formData.topics.length < 5) {
      setFormData({
        ...formData,
        topics: [...formData.topics, topicInput.trim()]
      })
      setTopicInput('')
    }
  }

  const removeTopic = (index) => {
    setFormData({
      ...formData,
      topics: formData.topics.filter((_, i) => i !== index)
    })
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Session Type */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">Session Type</label>
        <div className="grid grid-cols-2 gap-2">
          {SESSION_TYPES.map(type => (
            <button
              key={type.value}
              type="button"
              onClick={() => setFormData({ ...formData, session_type: type.value })}
              className={`p-3 rounded-lg border text-left transition-colors ${
                formData.session_type === type.value
                  ? 'border-primary-600 bg-primary-50 text-primary-700'
                  : 'border-gray-200 hover:border-primary-300'
              }`}
            >
              <p className="font-medium">{type.label}</p>
            </button>
          ))}
        </div>
      </div>

      {/* Session Mode */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">Session Mode</label>
        <div className="grid grid-cols-4 gap-2">
          {SESSION_MODES.map(mode => (
            <button
              key={mode.value}
              type="button"
              onClick={() => setFormData({ ...formData, session_mode: mode.value })}
              className={`p-2 rounded-lg border text-center transition-colors ${
                formData.session_mode === mode.value
                  ? 'border-primary-600 bg-primary-50 text-primary-700'
                  : 'border-gray-200 hover:border-primary-300'
              }`}
            >
              <p className="text-sm">{mode.label}</p>
            </button>
          ))}
        </div>
      </div>

      {/* Duration */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">Duration</label>
        <div className="flex space-x-2">
          {[30, 45, 60].map(duration => (
            <button
              key={duration}
              type="button"
              onClick={() => setFormData({ ...formData, duration_minutes: duration })}
              className={`px-4 py-2 rounded-lg border transition-colors ${
                formData.duration_minutes === duration
                  ? 'border-primary-600 bg-primary-50 text-primary-700'
                  : 'border-gray-200 hover:border-primary-300'
              }`}
            >
              {duration} min
            </button>
          ))}
        </div>
      </div>

      {/* Available Time Slots */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">Select Time</label>
        {availableSlots.length > 0 ? (
          <div className="grid grid-cols-3 gap-2 max-h-48 overflow-y-auto">
            {availableSlots.map((slot, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => setFormData({ ...formData, scheduled_start: slot.start })}
                className={`p-2 rounded-lg border text-center transition-colors ${
                  formData.scheduled_start === slot.start
                    ? 'border-primary-600 bg-primary-50 text-primary-700'
                    : 'border-gray-200 hover:border-primary-300'
                }`}
              >
                {new Date(slot.start).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </button>
            ))}
          </div>
        ) : (
          <p className="text-sm text-gray-500 text-center py-4">No available slots for selected date</p>
        )}
        {errors.scheduled_start && (
          <p className="mt-1 text-sm text-red-600">{errors.scheduled_start}</p>
        )}
      </div>

      {/* Topics */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">Topics to Discuss (Optional)</label>
        <div className="flex space-x-2">
          <input
            type="text"
            value={topicInput}
            onChange={(e) => setTopicInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addTopic())}
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            placeholder="Add a topic"
          />
          <button
            type="button"
            onClick={addTopic}
            className="px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200"
          >
            Add
          </button>
        </div>
        {formData.topics.length > 0 && (
          <div className="flex flex-wrap gap-2 mt-2">
            {formData.topics.map((topic, idx) => (
              <span
                key={idx}
                className="px-2 py-1 bg-gray-100 text-gray-700 text-sm rounded-full flex items-center"
              >
                {topic}
                <button
                  type="button"
                  onClick={() => removeTopic(idx)}
                  className="ml-2 text-gray-400 hover:text-red-500"
                >
                  ×
                </button>
              </span>
            ))}
          </div>
        )}
      </div>

      <Button type="submit" loading={isSubmitting} className="w-full">
        Confirm Booking
      </Button>
    </form>
  )
}

export default BookingForm