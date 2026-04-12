import React, { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { moodService } from '../services/mood'
import { MOOD_EMOJIS, MOOD_LABELS, EMOTIONS } from '../utils/constants'
import { toast } from 'react-hot-toast'
import {
  LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts'
import { format, subDays } from 'date-fns'

const MoodPage = () => {
  const { user } = useAuth()
  const queryClient = useQueryClient()
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0])
  const [formData, setFormData] = useState({
    overall_mood: 5,
    anxiety_level: 5,
    stress_level: 5,
    energy_level: 5,
    emotions: [],
    notes: '',
  })

  const { data: moodData, isLoading } = useQuery(
    ['moodHistory', 30],
    () => moodService.getMoodHistory(30),
    { enabled: !!user }
  )

  const { data: todayMood } = useQuery(
    ['mood', selectedDate],
    () => moodService.getMoodByDate(selectedDate),
    { enabled: !!user }
  )

  const createMutation = useMutation(
    (data) => moodService.createMood(data),
    {
      onSuccess: () => {
        queryClient.invalidateQueries(['moodHistory'])
        queryClient.invalidateQueries(['mood', selectedDate])
        toast.success('Mood entry saved!')
      },
      onError: () => {
        toast.error('Failed to save mood entry')
      }
    }
  )

  const updateMutation = useMutation(
    ({ id, data }) => moodService.updateMood(id, data),
    {
      onSuccess: () => {
        queryClient.invalidateQueries(['moodHistory'])
        queryClient.invalidateQueries(['mood', selectedDate])
        toast.success('Mood entry updated!')
      },
      onError: () => {
        toast.error('Failed to update mood entry')
      }
    }
  )

  useEffect(() => {
    if (todayMood?.checkin) {
      setFormData({
        overall_mood: todayMood.checkin.overall_mood || 5,
        anxiety_level: todayMood.checkin.anxiety_level || 5,
        stress_level: todayMood.checkin.stress_level || 5,
        energy_level: todayMood.checkin.energy_level || 5,
        emotions: todayMood.checkin.emotions || [],
        notes: todayMood.checkin.notes || '',
      })
    } else {
      setFormData({
        overall_mood: 5,
        anxiety_level: 5,
        stress_level: 5,
        energy_level: 5,
        emotions: [],
        notes: '',
      })
    }
  }, [todayMood])

  const handleSubmit = (e) => {
    e.preventDefault()
    if (todayMood?.checkin) {
      updateMutation.mutate({ id: todayMood.checkin.mood_id, data: formData })
    } else {
      createMutation.mutate({ ...formData, mood_date: selectedDate })
    }
  }

  const toggleEmotion = (emotion) => {
    setFormData(prev => ({
      ...prev,
      emotions: prev.emotions.includes(emotion)
        ? prev.emotions.filter(e => e !== emotion)
        : [...prev.emotions, emotion]
    }))
  }

  // Prepare chart data
  const chartData = moodData?.history?.map(m => ({
    date: format(new Date(m.mood_date), 'MMM dd'),
    mood: m.overall_mood,
    anxiety: m.anxiety_level,
    stress: m.stress_level,
    energy: m.energy_level,
  })) || []

  const stats = moodData?.statistics || {}

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Mood Tracker</h1>
        <p className="text-gray-600 mt-1">Track your emotional patterns over time</p>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <p className="text-sm text-gray-500">Average Mood</p>
          <p className="text-2xl font-bold text-gray-900">{stats.avg_mood || '-'}/10</p>
        </div>
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <p className="text-sm text-gray-500">Average Anxiety</p>
          <p className="text-2xl font-bold text-gray-900">{stats.avg_anxiety || '-'}/10</p>
        </div>
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <p className="text-sm text-gray-500">Average Stress</p>
          <p className="text-2xl font-bold text-gray-900">{stats.avg_stress || '-'}/10</p>
        </div>
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <p className="text-sm text-gray-500">Total Entries</p>
          <p className="text-2xl font-bold text-gray-900">{stats.total || 0}</p>
        </div>
      </div>

      {/* Mood Trend Chart */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Mood Trend</h2>
        {chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis domain={[1, 10]} />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="mood" stroke="#3b82f6" strokeWidth={2} dot={{ r: 4 }} />
              <Line type="monotone" dataKey="anxiety" stroke="#f59e0b" strokeWidth={2} dot={{ r: 4 }} />
              <Line type="monotone" dataKey="stress" stroke="#ef4444" strokeWidth={2} dot={{ r: 4 }} />
            </LineChart>
          </ResponsiveContainer>
        ) : (
          <p className="text-center text-gray-500 py-12">No mood data yet. Start tracking your mood!</p>
        )}
      </div>

      {/* Mood Entry Form */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">
          {todayMood?.checkin ? 'Update Mood Entry' : 'Log Your Mood'}
        </h2>
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Overall Mood</label>
              <div className="flex items-center space-x-2">
                <input
                  type="range"
                  min="1"
                  max="10"
                  value={formData.overall_mood}
                  onChange={(e) => setFormData({ ...formData, overall_mood: parseInt(e.target.value) })}
                  className="flex-1"
                />
                <span className="text-2xl">{MOOD_EMOJIS[formData.overall_mood]}</span>
                <span className="text-sm font-medium text-gray-600 w-12">{formData.overall_mood}/10</span>
              </div>
              <p className="text-sm text-gray-500 mt-1">{MOOD_LABELS[formData.overall_mood]}</p>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Anxiety Level</label>
              <input
                type="range"
                min="1"
                max="10"
                value={formData.anxiety_level}
                onChange={(e) => setFormData({ ...formData, anxiety_level: parseInt(e.target.value) })}
                className="w-full"
              />
              <p className="text-sm text-gray-500 mt-1">{formData.anxiety_level}/10</p>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Stress Level</label>
              <input
                type="range"
                min="1"
                max="10"
                value={formData.stress_level}
                onChange={(e) => setFormData({ ...formData, stress_level: parseInt(e.target.value) })}
                className="w-full"
              />
              <p className="text-sm text-gray-500 mt-1">{formData.stress_level}/10</p>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Energy Level</label>
              <input
                type="range"
                min="1"
                max="10"
                value={formData.energy_level}
                onChange={(e) => setFormData({ ...formData, energy_level: parseInt(e.target.value) })}
                className="w-full"
              />
              <p className="text-sm text-gray-500 mt-1">{formData.energy_level}/10</p>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">How are you feeling?</label>
            <div className="flex flex-wrap gap-2">
              {EMOTIONS.map(emotion => (
                <button
                  key={emotion}
                  type="button"
                  onClick={() => toggleEmotion(emotion)}
                  className={`px-3 py-1 rounded-full text-sm capitalize transition-colors
                    ${formData.emotions.includes(emotion)
                      ? 'bg-primary-600 text-white'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    }`}
                >
                  {emotion}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Notes</label>
            <textarea
              value={formData.notes}
              onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
              rows={3}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              placeholder="What's on your mind? (Optional)"
            />
          </div>

          <button
            type="submit"
            disabled={createMutation.isLoading || updateMutation.isLoading}
            className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors disabled:opacity-50"
          >
            {createMutation.isLoading || updateMutation.isLoading ? 'Saving...' : 'Save Mood Entry'}
          </button>
        </form>
      </div>
    </div>
  )
}

export default MoodPage