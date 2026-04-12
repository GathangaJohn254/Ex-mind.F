import React from 'react'
import {
  LineChart, Line, AreaChart, Area, BarChart, Bar, XAxis, YAxis,
  CartesianGrid, Tooltip, Legend, ResponsiveContainer, ReferenceLine
} from 'recharts'
import { Smile, TrendingUp, TrendingDown, Minus } from 'lucide-react'

const MoodChart = ({ data, type = 'line', height = 300 }) => {
  const getTrendIcon = () => {
    if (!data || data.length < 2) return null
    const lastTwo = data.slice(-2)
    const trend = lastTwo[1].mood - lastTwo[0].mood
    if (trend > 0.5) return <TrendingUp className="h-4 w-4 text-green-500" />
    if (trend < -0.5) return <TrendingDown className="h-4 w-4 text-red-500" />
    return <Minus className="h-4 w-4 text-gray-500" />
  }

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white p-3 rounded-lg shadow-lg border border-gray-200">
          <p className="text-sm font-medium text-gray-900">{label}</p>
          <p className="text-sm text-gray-600">Mood: <span className="font-semibold">{payload[0].value}/10</span></p>
          {payload[0].payload.anxiety && (
            <p className="text-sm text-gray-600">Anxiety: {payload[0].payload.anxiety}/10</p>
          )}
          {payload[0].payload.stress && (
            <p className="text-sm text-gray-600">Stress: {payload[0].payload.stress}/10</p>
          )}
          {payload[0].payload.energy && (
            <p className="text-sm text-gray-600">Energy: {payload[0].payload.energy}/10</p>
          )}
        </div>
      )
    }
    return null
  }

  const ChartComponent = {
    line: LineChart,
    area: AreaChart,
    bar: BarChart,
  }[type]

  const ChartLine = type === 'line' ? Line : type === 'area' ? Area : Bar

  return (
    <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-2">
          <Smile className="h-5 w-5 text-primary-600" />
          <h3 className="font-semibold text-gray-900">Mood Trend</h3>
        </div>
        {getTrendIcon()}
      </div>
      <ResponsiveContainer width="100%" height={height}>
        <ChartComponent data={data} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis dataKey="date" tick={{ fontSize: 12 }} />
          <YAxis domain={[1, 10]} tick={{ fontSize: 12 }} />
          <Tooltip content={<CustomTooltip />} />
          <Legend />
          <ReferenceLine y={5} stroke="#ccc" strokeDasharray="3 3" />
          <ChartLine
            type="monotone"
            dataKey="mood"
            stroke="#3b82f6"
            strokeWidth={2}
            fill="#3b82f6"
            fillOpacity={0.1}
            dot={{ r: 4, fill: '#3b82f6' }}
            activeDot={{ r: 6 }}
          />
          {data[0]?.anxiety && (
            <ChartLine
              type="monotone"
              dataKey="anxiety"
              stroke="#f59e0b"
              strokeWidth={2}
              dot={{ r: 3 }}
            />
          )}
          {data[0]?.stress && (
            <ChartLine
              type="monotone"
              dataKey="stress"
              stroke="#ef4444"
              strokeWidth={2}
              dot={{ r: 3 }}
            />
          )}
        </ChartComponent>
      </ResponsiveContainer>
    </div>
  )
}

export default MoodChart