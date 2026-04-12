import React, { useState } from 'react'
import { useQuery } from 'react-query'
import { adminService } from '../../services/admin'
import { formatCurrency } from '../../utils/helpers'
import { Download, TrendingUp, DollarSign, Users } from 'lucide-react'
import Button from '../common/Button'

const DonationManagement = () => {
  const [timeframe, setTimeframe] = useState('month')
  const { data: analytics, isLoading } = useQuery(
    ['donationAnalytics', timeframe],
    () => adminService.getDonationAnalytics(),
    { refetchInterval: 30000 }
  )

  const handleExport = async () => {
    try {
      const blob = await adminService.exportData('donations', null, null, 'csv')
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `donations_export_${new Date().toISOString().split('T')[0]}.csv`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      window.URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Export failed:', error)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-900">Donation Analytics</h2>
        <div className="flex space-x-2">
          <button
            onClick={() => setTimeframe('week')}
            className={`px-3 py-1 text-sm rounded-lg ${timeframe === 'week' ? 'bg-primary-600 text-white' : 'bg-gray-100 text-gray-600'}`}
          >
            Week
          </button>
          <button
            onClick={() => setTimeframe('month')}
            className={`px-3 py-1 text-sm rounded-lg ${timeframe === 'month' ? 'bg-primary-600 text-white' : 'bg-gray-100 text-gray-600'}`}
          >
            Month
          </button>
          <button
            onClick={() => setTimeframe('year')}
            className={`px-3 py-1 text-sm rounded-lg ${timeframe === 'year' ? 'bg-primary-600 text-white' : 'bg-gray-100 text-gray-600'}`}
          >
            Year
          </button>
          <Button onClick={handleExport} variant="outline" size="sm">
            <Download className="h-4 w-4 mr-1" />
            Export
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Total Donations</p>
              <p className="text-2xl font-bold text-gray-900">{analytics?.total_donations || 0}</p>
            </div>
            <div className="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center">
              <DollarSign className="h-5 w-5 text-green-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Total Amount</p>
              <p className="text-2xl font-bold text-gray-900">{formatCurrency(analytics?.total_amount || 0)}</p>
            </div>
            <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
              <TrendingUp className="h-5 w-5 text-blue-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Average Donation</p>
              <p className="text-2xl font-bold text-gray-900">{formatCurrency(analytics?.average_amount || 0)}</p>
            </div>
            <div className="w-10 h-10 bg-purple-100 rounded-full flex items-center justify-center">
              <Users className="h-5 w-5 text-purple-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Daily Breakdown */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <h3 className="font-medium text-gray-900 mb-4">Daily Donations</h3>
        <div className="space-y-3">
          {analytics?.daily?.slice(0, 10).map((day, index) => (
            <div key={index} className="flex items-center justify-between">
              <span className="text-sm text-gray-600">{day.date}</span>
              <div className="flex-1 mx-4">
                <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-green-500 rounded-full"
                    style={{ width: `${(day.amount / analytics.total_amount) * 100}%` }}
                  />
                </div>
              </div>
              <span className="text-sm font-medium text-gray-900">{formatCurrency(day.amount)}</span>
            </div>
          ))}
        </div>
      </div>

      {/* By Purpose */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <h3 className="font-medium text-gray-900 mb-4">Donations by Purpose</h3>
        <div className="space-y-3">
          {Object.entries(analytics?.by_purpose || {}).map(([purpose, amount]) => (
            <div key={purpose} className="flex items-center justify-between">
              <span className="text-sm text-gray-600 capitalize">{purpose.replace('_', ' ')}</span>
              <div className="flex-1 mx-4">
                <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-blue-500 rounded-full"
                    style={{ width: `${(amount / analytics.total_amount) * 100}%` }}
                  />
                </div>
              </div>
              <span className="text-sm font-medium text-gray-900">{formatCurrency(amount)}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default DonationManagement