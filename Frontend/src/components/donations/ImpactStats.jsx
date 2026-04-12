import React from 'react'
import { Heart, Users, TrendingUp, Clock, Globe, Award } from 'lucide-react'
import { formatCurrency } from '../../utils/helpers'

const ImpactStats = ({ stats }) => {
  const impactData = [
    {
      icon: Heart,
      label: 'Lives Touched',
      value: stats?.total_donations ? stats.total_donations * 10 : 0,
      description: 'Estimated people reached through our services',
    },
    {
      icon: Clock,
      label: 'Support Hours',
      value: stats?.total_donations ? Math.floor(stats.total_amount / 100) : 0,
      description: 'Hours of AI support provided',
    },
    {
      icon: Users,
      label: 'Crisis Interventions',
      value: stats?.total_donations ? Math.floor(stats.total_donations * 0.3) : 0,
      description: 'Crisis situations supported',
    },
    {
      icon: Globe,
      label: 'Communities Served',
      value: 47,
      description: 'Counties across Kenya',
    },
  ]

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {impactData.map((item, index) => (
          <div key={index} className="bg-gradient-to-br from-primary-50 to-secondary-50 rounded-xl p-4">
            <div className="flex items-center space-x-3 mb-3">
              <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center">
                <item.icon className="h-5 w-5 text-primary-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900">{item.value.toLocaleString()}</p>
                <p className="text-sm font-medium text-gray-700">{item.label}</p>
              </div>
            </div>
            <p className="text-xs text-gray-500">{item.description}</p>
          </div>
        ))}
      </div>

      <div className="bg-gray-50 rounded-xl p-4">
        <div className="flex items-center space-x-2 mb-3">
          <Award className="h-5 w-5 text-yellow-500" />
          <h3 className="font-semibold text-gray-900">Your Impact Matters</h3>
        </div>
        <div className="space-y-2 text-sm text-gray-600">
          <p>Every donation helps us:</p>
          <ul className="list-disc list-inside space-y-1 ml-2">
            <li>Keep our AI companion available 24/7</li>
            <li>Train and support our crisis volunteers</li>
            <li>Develop new therapeutic resources</li>
            <li>Reach underserved communities across Kenya</li>
            <li>Improve our platform with new features</li>
          </ul>
        </div>
      </div>

      <div className="bg-green-50 rounded-xl p-4 text-center">
        <p className="text-green-800 font-medium">"Together, we're making mental health support accessible to all Kenyans."</p>
        <p className="text-green-600 text-sm mt-2">— Ex-Mind Team</p>
      </div>
    </div>
  )
}

export default ImpactStats