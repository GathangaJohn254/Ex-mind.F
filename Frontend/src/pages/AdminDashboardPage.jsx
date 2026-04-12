import React, { useState } from 'react'
import { useQuery } from 'react-query'
import { adminService } from '../services/admin'
import { 
  Users, DollarSign, AlertTriangle, Calendar, TrendingUp, Activity, 
  Download, RefreshCw, Filter, BarChart3, PieChart 
} from 'lucide-react'
import { formatCurrency } from '../utils/helpers'
import LoadingSpinner from '../components/common/LoadingSpinner'
import DonationReports from '../components/reports/DonationReports'
import CrisisReport from '../components/reports/CrisisReport'
import UserActivityReports from '../components/reports/UserActivityReports'

const AdminDashboardPage = () => {
  const [dateRange, setDateRange] = useState({
    startDate: new Date(new Date().setDate(1)).toISOString().split('T')[0],
    endDate: new Date().toISOString().split('T')[0],
  })
  const [activeReport, setActiveReport] = useState('overview')

  const { data: stats, isLoading: statsLoading, refetch } = useQuery(
    'adminStats',
    () => adminService.getDashboardStats(),
    { refetchInterval: 30000 }
  )

  const { data: donationReport, isLoading: donationLoading } = useQuery(
    ['donationReport', dateRange],
    () => adminService.getDonationAnalytics(dateRange.startDate, dateRange.endDate),
    { enabled: activeReport === 'donations' }
  )

  const { data: crisisReport, isLoading: crisisLoading } = useQuery(
    ['crisisReport', dateRange],
    () => adminService.getCrisisAnalytics(dateRange.startDate, dateRange.endDate),
    { enabled: activeReport === 'crisis' }
  )

  const { data: userReport, isLoading: userLoading } = useQuery(
    ['userReport', dateRange],
    () => adminService.getUserAnalytics(dateRange.startDate, dateRange.endDate),
    { enabled: activeReport === 'users' }
  )

  if (statsLoading) {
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
      change: `+${stats?.users?.new_week || 0} this week`,
      icon: Users,
      color: 'bg-blue-500',
    },
    {
      title: 'Total Donations',
      value: formatCurrency(stats?.donations?.total_amount || 0),
      change: `${stats?.donations?.count || 0} donations`,
      icon: DollarSign,
      color: 'bg-green-500',
    },
    {
      title: 'Active Crises',
      value: stats?.crisis?.active || 0,
      change: `${stats?.crisis?.escalated || 0} escalated`,
      icon: AlertTriangle,
      color: 'bg-red-500',
    },
    {
      title: 'Today\'s Sessions',
      value: stats?.bookings?.today || 0,
      change: `${stats?.bookings?.completed || 0} completed`,
      icon: Calendar,
      color: 'bg-purple-500',
    },
  ]

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Admin Dashboard</h1>
          <p className="text-gray-600 mt-1">Overview of platform activity and metrics</p>
        </div>
        <button
          onClick={() => refetch()}
          className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100"
        >
          <RefreshCw className="h-5 w-5" />
        </button>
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
            <p className="text-xs text-gray-400 mt-2">{card.change}</p>
          </div>
        ))}
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-semibold text-gray-900">Recent Activity</h3>
            <Activity className="h-4 w-4 text-gray-400" />
          </div>
          <div className="space-y-2">
            {stats?.activity?.slice(0, 5).map((activity, idx) => (
              <div key={idx} className="text-sm text-gray-600 flex justify-between">
                <span>{activity.action}</span>
                <span className="text-gray-400">{activity.time}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-semibold text-gray-900">System Health</h3>
            <Activity className="h-4 w-4 text-gray-400" />
          </div>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">API Status</span>
              <span className="text-sm text-green-600">● Operational</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Database</span>
              <span className="text-sm text-green-600">● Connected</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Redis Cache</span>
              <span className="text-sm text-green-600">● Active</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Celery Workers</span>
              <span className="text-sm text-green-600">● 4 active</span>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-semibold text-gray-900">Quick Links</h3>
            <BarChart3 className="h-4 w-4 text-gray-400" />
          </div>
          <div className="space-y-2">
            <button className="w-full text-left text-sm text-primary-600 hover:text-primary-700">
              Export All Data →
            </button>
            <button className="w-full text-left text-sm text-primary-600 hover:text-primary-700">
              Generate Monthly Report →
            </button>
            <button className="w-full text-left text-sm text-primary-600 hover:text-primary-700">
              View Audit Logs →
            </button>
          </div>
        </div>
      </div>

      {/* Reports Section */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-lg font-semibold text-gray-900">Analytics</h2>
          <div className="flex items-center space-x-2">
            <input
              type="date"
              value={dateRange.startDate}
              onChange={(e) => setDateRange({ ...dateRange, startDate: e.target.value })}
              className="px-3 py-1 border border-gray-300 rounded-lg text-sm"
            />
            <span className="text-gray-500">to</span>
            <input
              type="date"
              value={dateRange.endDate}
              onChange={(e) => setDateRange({ ...dateRange, endDate: e.target.value })}
              className="px-3 py-1 border border-gray-300 rounded-lg text-sm"
            />
          </div>
        </div>

        <div className="flex space-x-2 border-b border-gray-200 mb-6">
          {['overview', 'donations', 'crisis', 'users'].map(tab => (
            <button
              key={tab}
              onClick={() => setActiveReport(tab)}
              className={`px-4 py-2 text-sm font-medium capitalize transition-colors ${
                activeReport === tab
                  ? 'text-primary-600 border-b-2 border-primary-600'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              {tab}
            </button>
          ))}
        </div>

        {activeReport === 'overview' && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <DonationReports data={donationReport} isLoading={donationLoading} />
            <CrisisReport data={crisisReport} isLoading={crisisLoading} />
          </div>
        )}
        {activeReport === 'donations' && <DonationReports data={donationReport} isLoading={donationLoading} />}
        {activeReport === 'crisis' && <CrisisReport data={crisisReport} isLoading={crisisLoading} />}
        {activeReport === 'users' && <UserActivityReports data={userReport} isLoading={userLoading} />}
      </div>
    </div>
  )
}

export default AdminDashboardPage