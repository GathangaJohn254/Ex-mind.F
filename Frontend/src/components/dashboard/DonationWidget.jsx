import React from 'react'
import { Link } from 'react-router-dom'
import { Heart, TrendingUp } from 'lucide-react'
import { formatCurrency } from '../../utils/helpers'

const DonationWidget = ({ stats, isLoading }) => {
  if (isLoading) {
    return (
      <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
        <div className="animate-pulse">
          <div className="h-4 bg-gray-200 rounded w-1/3 mb-4"></div>
          <div className="h-8 bg-gray-200 rounded w-1/2 mb-2"></div>
          <div className="h-4 bg-gray-200 rounded w-2/3"></div>
        </div>
      </div>
    )
  }

  const totalAmount = stats?.total_amount || 0
  const totalDonations = stats?.total_donations || 0

  return (
    <div className="bg-gradient-to-br from-pink-50 to-rose-50 rounded-xl p-4 shadow-sm border border-pink-100">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-2">
          <Heart className="h-5 w-5 text-pink-600" />
          <h3 className="font-semibold text-gray-900">Impact Made</h3>
        </div>
        <Link to="/donations" className="text-sm text-pink-600 hover:text-pink-700">
          Donate
        </Link>
      </div>

      <p className="text-2xl font-bold text-gray-900">{formatCurrency(totalAmount)}</p>
      <p className="text-sm text-gray-600">raised from {totalDonations} donations</p>

      <div className="mt-3 pt-3 border-t border-pink-200">
        <div className="flex items-center justify-between text-sm">
          <span className="text-gray-600">This month</span>
          <span className="font-medium text-gray-900">{formatCurrency(stats?.monthly_amount || 0)}</span>
        </div>
        <div className="flex items-center justify-between text-sm mt-1">
          <span className="text-gray-600">Avg. donation</span>
          <span className="font-medium text-gray-900">{formatCurrency(stats?.average_amount || 0)}</span>
        </div>
      </div>
    </div>
  )
}

export default DonationWidget