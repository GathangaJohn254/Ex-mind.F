import React, { useState } from 'react'
import { Heart, Phone, Eye, EyeOff, Lock } from 'lucide-react'
import { DONATION_AMOUNTS, DONATION_PURPOSES } from '../../utils/constants'
import { formatCurrency, formatPhoneNumber } from '../../utils/helpers'
import Button from '../common/Button'

const DonationForm = ({ onSubmit, isSubmitting }) => {
  const [selectedAmount, setSelectedAmount] = useState(null)
  const [customAmount, setCustomAmount] = useState('')
  const [formData, setFormData] = useState({
    purpose: 'general',
    is_anonymous: false,
    display_name: '',
    phone_number: '',
  })
  const [errors, setErrors] = useState({})

  const getDonationAmount = () => {
    if (selectedAmount) return selectedAmount
    if (customAmount) return parseFloat(customAmount)
    return null
  }

  const validateForm = () => {
    const newErrors = {}
    const amount = getDonationAmount()
    if (!amount) newErrors.amount = 'Please select or enter an amount'
    else if (amount < 10) newErrors.amount = 'Minimum donation is 10 KES'
    else if (amount > 150000) newErrors.amount = 'Maximum donation is 150,000 KES'
    
    if (!formData.phone_number) newErrors.phone_number = 'Phone number is required'
    else if (!/^(0|\+?254)7\d{8}$/.test(formData.phone_number.replace(/\s/g, ''))) {
      newErrors.phone_number = 'Invalid Kenyan phone number'
    }
    
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!validateForm()) return
    onSubmit({
      amount: getDonationAmount(),
      ...formData,
      phone_number: formatPhoneNumber(formData.phone_number)
    })
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Amount Selection */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">Select Amount (KES)</label>
        <div className="grid grid-cols-3 gap-2 mb-3">
          {DONATION_AMOUNTS.map(amount => (
            <button
              key={amount}
              type="button"
              onClick={() => {
                setSelectedAmount(amount)
                setCustomAmount('')
              }}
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
            onChange={(e) => {
              setCustomAmount(e.target.value)
              setSelectedAmount(null)
            }}
            className={`w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 ${
              errors.amount ? 'border-red-500' : 'border-gray-300'
            }`}
            min="10"
            max="150000"
          />
          {errors.amount && <p className="mt-1 text-sm text-red-600">{errors.amount}</p>}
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
        <label className="block text-sm font-medium text-gray-700 mb-2 flex items-center">
          <Phone className="h-4 w-4 mr-2 text-gray-500" />
          M-Pesa Phone Number
        </label>
        <input
          type="tel"
          value={formData.phone_number}
          onChange={(e) => setFormData({ ...formData, phone_number: e.target.value })}
          placeholder="0712345678"
          className={`w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 ${
            errors.phone_number ? 'border-red-500' : 'border-gray-300'
          }`}
        />
        {errors.phone_number && <p className="mt-1 text-sm text-red-600">{errors.phone_number}</p>}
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
          <label htmlFor="anonymous" className="ml-2 text-sm text-gray-700 flex items-center">
            {formData.is_anonymous ? <EyeOff className="h-3 w-3 mr-1" /> : <Eye className="h-3 w-3 mr-1" />}
            Make this donation anonymous
          </label>
        </div>
      </div>

      {formData.is_anonymous && (
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Display Name (Optional)</label>
          <input
            type="text"
            value={formData.display_name}
            onChange={(e) => setFormData({ ...formData, display_name: e.target.value })}
            placeholder="Anonymous Donor"
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>
      )}

      {/* Security Note */}
      <div className="bg-gray-50 rounded-lg p-3 flex items-start space-x-2">
        <Lock className="h-4 w-4 text-gray-500 mt-0.5" />
        <p className="text-xs text-gray-500">
          Your payment is securely processed through Safaricom M-Pesa. We never store your PIN or banking details.
        </p>
      </div>

      <Button type="submit" loading={isSubmitting} className="w-full">
        <Heart className="h-4 w-4 mr-2" />
        Donate Now
      </Button>
    </form>
  )
}

export default DonationForm