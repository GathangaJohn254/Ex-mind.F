import React, { useState } from 'react'
import { useDonations } from '../../hooks/useDonations'
import { Heart, TrendingUp, Users, Award, Calendar } from 'lucide-react'
import DonationForm from './DonationForm'
import DonationHistory from './DonationHistory'
import ImpactStats from './ImpactStats'
import MpesaPayment from './MpesaPayment'
import { formatCurrency } from '../../utils/helpers'
import LoadingSpinner from '../common/LoadingSpinner'

const DonationPage = () => {
  const [showPaymentModal, setShowPaymentModal] = useState(false)
  const [pendingDonation, setPendingDonation] = useState(null)
  const {
    stats,
    statsLoading,
    history,
    historyLoading,
    leaderboard,
    createDonation,
    isCreating,
    getReceipt,
  } = useDonations()

  const [activeTab, setActiveTab] = useState('donate')

  const handleDonationSubmit = async (data) => {
    const result = await createDonation(data)
    if (result?.checkout_request_id) {
      setPendingDonation(result)
      setShowPaymentModal(true)
    }
  }

  if (statsLoading) {
    return (
      <div className="flex justify-center py-12">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Support Ex-Mind</h1>
        <p className="text-gray-600 mt-1">Your donation helps us provide free mental health support</p>
      </div>

      {/* Impact Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-gradient-to-r from-pink-500 to-rose-500 rounded-xl p-4 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm opacity-90">Total Donations</p>
              <p className="text-2xl font-bold">{stats?.total_donations || 0}</p>
            </div>
            <Heart className="h-8 w-8 opacity-80" />
          </div>
        </div>
        <div className="bg-gradient-to-r from-blue-500 to-cyan-500 rounded-xl p-4 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm opacity-90">Total Raised</p>
              <p className="text-2xl font-bold">{formatCurrency(stats?.total_amount || 0)}</p>
            </div>
            <TrendingUp className="h-8 w-8 opacity-80" />
          </div>
        </div>
        <div className="bg-gradient-to-r from-green-500 to-emerald-500 rounded-xl p-4 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm opacity-90">Average Donation</p>
              <p className="text-2xl font-bold">{formatCurrency(stats?.average_amount || 0)}</p>
            </div>
            <Users className="h-8 w-8 opacity-80" />
          </div>
        </div>
        <div className="bg-gradient-to-r from-purple-500 to-indigo-500 rounded-xl p-4 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm opacity-90">Top Donor</p>
              <p className="text-lg font-bold truncate">{leaderboard?.top_donor?.name || '-'}</p>
            </div>
            <Award className="h-8 w-8 opacity-80" />
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex space-x-2 border-b border-gray-200">
        <button
          onClick={() => setActiveTab('donate')}
          className={`px-4 py-2 text-sm font-medium transition-colors ${
            activeTab === 'donate'
              ? 'text-primary-600 border-b-2 border-primary-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          Donate
        </button>
        <button
          onClick={() => setActiveTab('history')}
          className={`px-4 py-2 text-sm font-medium transition-colors ${
            activeTab === 'history'
              ? 'text-primary-600 border-b-2 border-primary-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          My Donations
        </button>
        <button
          onClick={() => setActiveTab('impact')}
          className={`px-4 py-2 text-sm font-medium transition-colors ${
            activeTab === 'impact'
              ? 'text-primary-600 border-b-2 border-primary-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          Our Impact
        </button>
        <button
          onClick={() => setActiveTab('leaderboard')}
          className={`px-4 py-2 text-sm font-medium transition-colors ${
            activeTab === 'leaderboard'
              ? 'text-primary-600 border-b-2 border-primary-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          Leaderboard
        </button>
      </div>

      {/* Content */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        {activeTab === 'donate' && (
          <DonationForm onSubmit={handleDonationSubmit} isSubmitting={isCreating} />
        )}

        {activeTab === 'history' && (
          <DonationHistory
            history={history}
            isLoading={historyLoading}
            onDownloadReceipt={getReceipt}
          />
        )}

        {activeTab === 'impact' && (
          <ImpactStats stats={stats} />
        )}

        {activeTab === 'leaderboard' && (
          <div className="space-y-4">
            {leaderboard?.leaderboard?.map((donor, index) => (
              <div key={donor.user_id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center space-x-3">
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                    index === 0 ? 'bg-yellow-100 text-yellow-600' :
                    index === 1 ? 'bg-gray-300 text-gray-600' :
                    index === 2 ? 'bg-orange-100 text-orange-600' :
                    'bg-gray-100 text-gray-500'
                  }`}>
                    {index + 1}
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">{donor.name}</p>
                    <p className="text-sm text-gray-500">{donor.donation_count} donations</p>
                  </div>
                </div>
                <p className="font-semibold text-gray-900">{formatCurrency(donor.total_amount)}</p>
              </div>
            ))}
            {(!leaderboard?.leaderboard?.length) && (
              <div className="text-center py-8">
                <Award className="h-12 w-12 text-gray-300 mx-auto mb-3" />
                <p className="text-gray-500">Be the first to appear on the leaderboard!</p>
              </div>
            )}
          </div>
        )}
      </div>

      {/* M-Pesa Payment Modal */}
      <MpesaPayment
        isOpen={showPaymentModal}
        onClose={() => setShowPaymentModal(false)}
        donation={pendingDonation}
        onSuccess={() => {
          setShowPaymentModal(false)
          // Refresh history and stats
        }}
      />
    </div>
  )
}

export default DonationPage