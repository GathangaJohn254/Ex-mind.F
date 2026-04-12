import React, { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { donationService } from '../services/donations'
import { mpesaService } from '../services/mpesa'
import { DONATION_AMOUNTS, DONATION_PURPOSES } from '../utils/constants'
import { formatCurrency } from '../utils/helpers'
import { toast } from 'react-hot-toast'
import { Heart, TrendingUp, Users, AlertCircle, CheckCircle, XCircle } from 'lucide-react'
import PaymentModal from '../components/donations/PaymentModal'
import DonationHistory from '../components/donations/DonationHistory'

const DonationsPage = () => {
  const { user } = useAuth()
  const queryClient = useQueryClient()
  const [showPaymentModal, setShowPaymentModal] = useState(false)
  const [donationData, setDonationData] = useState(null)
  const [customAmount, setCustomAmount] = useState('')
  const [selectedAmount, setSelectedAmount] = useState(null)
  const [formData, setFormData] = useState({
    purpose: 'general',
    is_anonymous: false,
    display_name: '',
    phone_number: '',
  })

  const { data: stats, isLoading: statsLoading } = useQuery(
    'donationStats',
    () => donationService.getStats(),
    { refetchInterval: 30000 }
  )

  const { data: history, isLoading: historyLoading } = useQuery(
    'donationHistory',
    () => donationService.getDonations(),
    { enabled: !!user }
  )

  const createDonationMutation = useMutation(
    (data) => donationService.createDonation(data),
    {
      onSuccess: (data) => {
        setDonationData(data)
        setShowPaymentModal(true)
      },
      onError: (error) => {
        toast.error(error.response?.data?.message || 'Failed to create donation')
      }
    }
  )

  const handleAmountSelect = (amount) => {
    setSelectedAmount(amount)
    setCustomAmount('')
  }

  const handleCustomAmount = (e) => {
    setCustomAmount(e.target.value)
    setSelectedAmount(null)
  }

  const getDonationAmount = () => {
    if (selectedAmount) return selectedAmount
    if (customAmount) return parseFloat(customAmount)
    return null
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    const amount = getDonationAmount()
    if (!amount || amount < 10) {
      toast.error('Please enter a valid amount (minimum 10 KES)')
      return
    }
    if (!formData.phone_number) {
      toast.error('Phone number is required for M-Pesa payment')
      return
    }

    createDonationMutation.mutate({
      amount,
      ...formData,
      payment_method: 'mpesa'
    })
  }

  const handlePaymentSuccess = () => {
    setShowPaymentModal(false)
    queryClient.invalidateQueries('donationHistory')
    queryClient.invalidateQueries('donationStats')
    toast.success('Thank you for your donation!')
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Support Ex-Mind</h1>
        <p className="text-gray-600 mt-1">Your donation helps us provide free mental health support to those who need it most</p>
      </div>

      {/* Impact Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Total Donations</p>
              <p className="text-2xl font-bold text-gray-900">{stats?.total_donations || 0}</p>
            </div>
            <div className="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center">
              <Heart className="h-5 w-5 text-green-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Total Raised</p>
              <p className="text-2xl font-bold text-gray-900">{formatCurrency(stats?.total_amount || 0)}</p>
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
              <p className="text-2xl font-bold text-gray-900">{formatCurrency(stats?.average_amount || 0)}</p>
            </div>
            <div className="w-10 h-10 bg-purple-100 rounded-full flex items-center justify-center">
              <Users className="h-5 w-5 text-purple-600" />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Donors</p>
              <p className="text-2xl font-bold text-gray-900">{stats?.total_donors || 0}</p>
            </div>
            <div className="w-10 h-10 bg-orange-100 rounded-full flex items-center justify-center">
              <Users className="h-5 w-5 text-orange-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Donation Form */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Make a Donation</h2>
          
          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Amount Selection */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Select Amount (KES)</label>
              <div className="grid grid-cols-3 gap-2 mb-3">
                {DONATION_AMOUNTS.map(amount => (
                  <button
                    key={amount}
                    type="button"
                    onClick={() => handleAmountSelect(amount)}
                    className={`py-2 px-4 rounded-lg border transition-colors ${
                      selectedAmount === amount
                        ? 'bg-primary-600 text-white border-primary-600'
                        : 'border-gray-300 text-gray-700 hover:border-primary-500'
                    }`}
                  >
                    {formatCurrency(amount, 'KES')}
                  </button>
                ))}
              </div>
              <div>
                <input
                  type="number"
                  placeholder="Custom amount"
                  value={customAmount}
                  onChange={handleCustomAmount}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  min="10"
                  max="150000"
                />
                <p className="text-xs text-gray-500 mt-1">Minimum 10 KES, Maximum 150,000 KES</p>
              </div>
            </div>

            {/* Purpose */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Donation Purpose</label>
              <select
                value={formData.purpose}
                onChange={(e) => setFormData({ ...formData, purpose: e.target.value })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                {DONATION_PURPOSES.map(purpose => (
                  <option key={purpose.value} value={purpose.value}>{purpose.label}</option>
                ))}
              </select>
            </div>

            {/* M-Pesa Phone */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">M-Pesa Phone Number</label>
              <input
                type="tel"
                value={formData.phone_number}
                onChange={(e) => setFormData({ ...formData, phone_number: e.target.value })}
                placeholder="0712345678"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                required
              />
              <p className="text-xs text-gray-500 mt-1">You'll receive a payment prompt on this number</p>
            </div>

            {/* Anonymity */}
            <div className="flex items-center justify-between">
              <div className="flex items-center">
                <input
                  type="checkbox"
                  id="anonymous"
                  checked={formData.is_anonymous}
                  onChange={(e) => setFormData({ ...formData, is_anonymous: e.target.checked })}
                  className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                />
                <label htmlFor="anonymous" className="ml-2 text-sm text-gray-700">
                  Make this donation anonymous
                </label>
              </div>
            </div>

            {formData.is_anonymous && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Display Name (Optional)</label>
                <input
                  type="text"
                  value={formData.display_name}
                  onChange={(e) => setFormData({ ...formData, display_name: e.target.value })}
                  placeholder="Anonymous Donor"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                />
              </div>
            )}

            <button
              type="submit"
              disabled={createDonationMutation.isLoading}
              className="w-full py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors disabled:opacity-50"
            >
              {createDonationMutation.isLoading ? 'Processing...' : 'Donate Now'}
            </button>
          </form>
        </div>

        {/* Impact Message */}
        <div className="bg-gradient-to-br from-primary-50 to-secondary-50 rounded-xl p-6">
          <div className="text-center mb-6">
            <Heart className="h-12 w-12 text-primary-600 mx-auto mb-3" />
            <h3 className="text-xl font-bold text-gray-900">Your Impact Matters</h3>
            <p className="text-gray-600 mt-2">
              Every donation helps us provide free mental health support to those who need it most.
            </p>
          </div>

          <div className="space-y-4">
            <div className="flex items-start space-x-3">
              <CheckCircle className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
              <div>
                <p className="font-medium text-gray-900">24/7 AI Support</p>
                <p className="text-sm text-gray-600">Keep our AI companion available around the clock</p>
              </div>
            </div>
            <div className="flex items-start space-x-3">
              <CheckCircle className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
              <div>
                <p className="font-medium text-gray-900">Volunteer Training</p>
                <p className="text-sm text-gray-600">Support our crisis responders with ongoing training</p>
              </div>
            </div>
            <div className="flex items-start space-x-3">
              <CheckCircle className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
              <div>
                <p className="font-medium text-gray-900">Platform Development</p>
                <p className="text-sm text-gray-600">Help us build better tools for mental wellness</p>
              </div>
            </div>
            <div className="flex items-start space-x-3">
              <CheckCircle className="h-5 w-5 text-green-600 flex-shrink-0 mt-0.5" />
              <div>
                <p className="font-medium text-gray-900">Community Outreach</p>
                <p className="text-sm text-gray-600">Reach underserved communities across Kenya</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Donation History */}
      <DonationHistory history={history?.donations} isLoading={historyLoading} />

      {/* Payment Modal */}
      <PaymentModal
        isOpen={showPaymentModal}
        onClose={() => setShowPaymentModal(false)}
        onSuccess={handlePaymentSuccess}
        donation={donationData}
      />
    </div>
  )
}

export default DonationsPage