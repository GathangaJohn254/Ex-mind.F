import React from 'react'
import { useQuery } from 'react-query'
import { adminService } from '../../services/admin'
import { Users, DollarSign, AlertTriangle, Calendar, TrendingUp, Activity } from 'lucide-react'
import LoadingSpinner from '../common/LoadingSpinner'

const AdminDashboard = () => {
  const { data: stats, isLoading } = useQuery('adminStats', () => adminService.getDashboardStats())

  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  const cards = [
    {
      title: 'Total Users',
      value: stats?.users?.total || 0,
      icon: Users,
      color: 'bg-blue-500',
      trend: `+${stats?.users?.new_week || 0} this week`,
    },
    {
      title: 'Total Donations',
      value: `KES ${stats?.donations?.total_amount?.toLocaleString() || 0}`,
      icon: DollarSign,
      color: 'bg-green-500',
      trend: `${stats?.donations?.count || 0} donations`,
    },
    {
      title: 'Crisis Alerts',
      value: stats?.crisis?.today || 0,
      icon: AlertTriangle,
      color: 'bg-red-500',
      trend: `${stats?.crisis?.escalated || 0} escalated`,
    },
    {
      title: 'Active Volunteers',
      value: stats?.users?.total_volunteers || 0,
      icon: Users,
      color: 'bg-purple-500',
      trend: `${stats?.bookings?.today || 0} sessions today`,
    },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Admin Dashboard</h1>
        <p className="text-gray-600 mt-1">Overview of platform activity and metrics</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {cards.map((card, index) => (
          <div key={index} className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
            <div className="flex items-center justify-between mb-3">
              <div className={`w-10 h-10 ${card.color} rounded-lg flex items-center justify-center`}>
                <card.icon className="h-5 w-5 text-white" />
              </div>
              <TrendingUp className="h-4 w-4 text-green-500" />
            </div>
            <p className="text-2xl font-bold text-gray-900">{card.value}</p>
            <p className="text-sm text-gray-500 mt-1">{card.title}</p>
            <p className="text-xs text-gray-400 mt-2">{card.trend}</p>
          </div>
        ))}
      </div>

      {/* Recent Activity */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h2>
        <div className="space-y-3">
          {stats?.activity?.map((activity, index) => (
            <div key={index} className="flex items-center justify-between py-2 border-b border-gray-100 last:border-0">
              <div className="flex items-center space-x-3">
                <Activity className="h-4 w-4 text-gray-400" />
                <span className="text-sm text-gray-600">{activity.action}</span>
              </div>
              <span className="text-xs text-gray-400">{activity.time}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default AdminDashboard