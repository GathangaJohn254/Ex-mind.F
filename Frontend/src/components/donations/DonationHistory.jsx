import React, { useState } from 'react'
import { Download, ChevronDown, ChevronUp, Calendar, Tag, Eye, EyeOff } from 'lucide-react'
import { formatCurrency, formatDate } from '../../utils/helpers'

const DonationHistory = ({ history, isLoading, onDownloadReceipt }) => {
  const [expandedId, setExpandedId] = useState(null)

  const getStatusBadge = (status) => {
    switch(status) {
      case 'completed':
        return <span className="px-2 py-0.5 text-xs rounded-full bg-green-100 text-green-800">Completed</span>
      case 'pending':
        return <span className="px-2 py-0.5 text-xs rounded-full bg-yellow-100 text-yellow-800">Pending</span>
      case 'failed':
        return <span className="px-2 py-0.5 text-xs rounded-full bg-red-100 text-red-800">Failed</span>
      default:
        return <span className="px-2 py-0.5 text-xs rounded-full bg-gray-100 text-gray-800">{status}</span>
    }
  }

  if (isLoading) {
    return (
      <div className="animate-pulse space-y-3">
        <div className="h-16 bg-gray-200 rounded-lg"></div>
        <div className="h-16 bg-gray-200 rounded-lg"></div>
      </div>
    )
  }

  if (!history?.length) {
    return (
      <div className="bg-white rounded-xl p-8 text-center border border-gray-100">
        <Heart className="h-12 w-12 text-gray-300 mx-auto mb-3" />
        <p className="text-gray-500">No donation history yet</p>
        <p className="text-sm text-gray-400">Your donations will appear here</p>
      </div>
    )
  }

  return (
    <div className="space-y-3">
      {history.map((donation) => (
        <div
          key={donation.donation_id}
          className="bg-white rounded-xl border border-gray-100 overflow-hidden"
        >
          <button
            onClick={() => setExpandedId(expandedId === donation.donation_id ? null : donation.donation_id)}
            className="w-full p-4 text-left hover:bg-gray-50 transition-colors"
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <div className="text-2xl">💝</div>
                <div>
                  <div className="flex items-center space-x-2">
                    <p className="font-medium text-gray-900">{formatCurrency(donation.amount)}</p>
                    {getStatusBadge(donation.payment_status)}
                    {donation.is_anonymous && (
                      <EyeOff className="h-3 w-3 text-gray-400" title="Anonymous" />
                    )}
                  </div>
                  <p className="text-sm text-gray-500">{formatDate(donation.created_at)}</p>
                </div>
              </div>
              <div className="flex items-center space-x-2">
                {donation.payment_status === 'completed' && (
                  <button
                    onClick={(e) => {
                      e.stopPropagation()
                      onDownloadReceipt?.(donation.donation_id)
                    }}
                    className="p-2 text-gray-400 hover:text-primary-600 rounded-lg"
                    title="Download Receipt"
                  >
                    <Download className="h-4 w-4" />
                  </button>
                )}
                {expandedId === donation.donation_id ? (
                  <ChevronUp className="h-5 w-5 text-gray-400" />
                ) : (
                  <ChevronDown className="h-5 w-5 text-gray-400" />
                )}
              </div>
            </div>
          </button>

          {expandedId === donation.donation_id && (
            <div className="p-4 pt-0 border-t border-gray-100 bg-gray-50">
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-gray-500">Receipt Number</p>
                  <p className="font-medium text-gray-900">{donation.receipt_number || 'Pending'}</p>
                </div>
                <div>
                  <p className="text-gray-500">Transaction ID</p>
                  <p className="font-medium text-gray-900">{donation.transaction_id || 'Pending'}</p>
                </div>
                <div>
                  <p className="text-gray-500">Purpose</p>
                  <p className="font-medium text-gray-900 capitalize">{donation.purpose?.replace('_', ' ')}</p>
                </div>
                <div>
                  <p className="text-gray-500">Payment Method</p>
                  <p className="font-medium text-gray-900">M-Pesa</p>
                </div>
              </div>
              {donation.payment_status === 'completed' && (
                <button
                  onClick={() => onDownloadReceipt?.(donation.donation_id)}
                  className="mt-4 text-sm text-primary-600 hover:text-primary-700 flex items-center"
                >
                  <Download className="h-4 w-4 mr-1" />
                  Download Receipt
                </button>
              )}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}

export default DonationHistory