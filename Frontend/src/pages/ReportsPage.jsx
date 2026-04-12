import React, { useState } from 'react'
import { useQuery } from 'react-query'
import { reportsService } from '../services/reports'
import { BarChart3, Download, Calendar, Filter, FileText, TrendingUp, AlertTriangle, Users } from 'lucide-react'
import DonationReports from '../components/reports/DonationReports'
import CrisisReport from '../components/reports/CrisisReport'
import UserActivityReports from '../components/reports/UserActivityReports'
import ExportReports from '../components/reports/ExportReports'
import LoadingSpinner from '../components/common/LoadingSpinner'

const ReportsPage = () => {
  const [activeTab, setActiveTab] = useState('donations')
  const [dateRange, setDateRange] = useState({
    startDate: new Date(new Date().setDate(1)).toISOString().split('T')[0],
    endDate: new Date().toISOString().split('T')[0],
  })

  const { data: donationData, isLoading: donationLoading } = useQuery(
    ['donationReports', dateRange],
    () => reportsService.getDonationReport(dateRange.startDate, dateRange.endDate),
    { enabled: activeTab === 'donations' }
  )

  const { data: crisisData, isLoading: crisisLoading } = useQuery(
    ['crisisReports', dateRange],
    () => reportsService.getCrisisReport(dateRange.startDate, dateRange.endDate),
    { enabled: activeTab === 'crisis' }
  )

  const { data: userData, isLoading: userLoading } = useQuery(
    ['userReports', dateRange],
    () => reportsService.getUserActivityReport(dateRange.startDate, dateRange.endDate),
    { enabled: activeTab === 'users' }
  )

  const tabs = [
    { id: 'donations', label: 'Donations', icon: TrendingUp },
    { id: 'crisis', label: 'Crisis', icon: AlertTriangle },
    { id: 'users', label: 'User Activity', icon: Users },
    { id: 'export', label: 'Export', icon: Download },
  ]

  const isLoading = (activeTab === 'donations' && donationLoading) ||
                    (activeTab === 'crisis' && crisisLoading) ||
                    (activeTab === 'users' && userLoading)

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Reports</h1>
        <p className="text-gray-600 mt-1">View and export platform analytics</p>
      </div>

      {/* Date Range Picker */}
      {activeTab !== 'export' && (
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex flex-wrap items-center gap-4">
            <div className="flex items-center space-x-2">
              <Calendar className="h-5 w-5 text-gray-500" />
              <span className="text-sm font-medium text-gray-700">Date Range:</span>
            </div>
            <div className="flex items-center space-x-2">
              <input
                type="date"
                value={dateRange.startDate}
                onChange={(e) => setDateRange({ ...dateRange, startDate: e.target.value })}
                className="px-3 py-1 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
              <span className="text-gray-500">to</span>
              <input
                type="date"
                value={dateRange.endDate}
                onChange={(e) => setDateRange({ ...dateRange, endDate: e.target.value })}
                className="px-3 py-1 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
            </div>
            <button
              onClick={() => {
                const lastMonth = new Date()
                lastMonth.setMonth(lastMonth.getMonth() - 1)
                setDateRange({
                  startDate: lastMonth.toISOString().split('T')[0],
                  endDate: new Date().toISOString().split('T')[0],
                })
              }}
              className="text-sm text-primary-600 hover:text-primary-700"
            >
              Last 30 Days
            </button>
            <button
              onClick={() => {
                const lastYear = new Date()
                lastYear.setFullYear(lastYear.getFullYear() - 1)
                setDateRange({
                  startDate: lastYear.toISOString().split('T')[0],
                  endDate: new Date().toISOString().split('T')[0],
                })
              }}
              className="text-sm text-primary-600 hover:text-primary-700"
            >
              Last Year
            </button>
          </div>
        </div>
      )}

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
        {isLoading ? (
          <div className="flex justify-center py-12">
            <LoadingSpinner size="lg" />
          </div>
        ) : (
          <>
            {activeTab === 'donations' && <DonationReports data={donationData} />}
            {activeTab === 'crisis' && <CrisisReport data={crisisData} />}
            {activeTab === 'users' && <UserActivityReports data={userData} />}
            {activeTab === 'export' && <ExportReports />}
          </>
        )}
      </div>
    </div>
  )
}

export default ReportsPage