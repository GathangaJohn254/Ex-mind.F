import React, { useEffect } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { CheckCircle, Download, Mail, Printer, Heart, ArrowRight } from 'lucide-react'
import Button from '../components/common/Button'

const PaymentSuccessPage = () => {
  const navigate = useNavigate()
  const location = useLocation()
  const donation = location.state?.donation

  useEffect(() => {
    if (!donation) {
      navigate('/donations')
    }
  }, [donation, navigate])

  if (!donation) return null

  const handleDownloadReceipt = () => {
    // Receipt download logic
    window.open(`/api/v1/donations/${donation.donation_id}/receipt`, '_blank')
  }

  const handleEmailReceipt = () => {
    // Email receipt logic
    alert('Receipt will be sent to your email')
  }

  const handlePrint = () => {
    window.print()
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50 flex items-center justify-center py-12 px-4">
      <div className="max-w-2xl w-full bg-white rounded-2xl shadow-xl overflow-hidden">
        <div className="bg-gradient-to-r from-green-500 to-emerald-500 p-8 text-center">
          <CheckCircle className="h-16 w-16 text-white mx-auto mb-4" />
          <h1 className="text-2xl font-bold text-white">Payment Successful!</h1>
          <p className="text-green-100 mt-2">Thank you for your donation</p>
        </div>

        <div className="p-8">
          {/* Donation Summary */}
          <div className="bg-gray-50 rounded-xl p-6 mb-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Donation Summary</h2>
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-gray-600">Amount</span>
                <span className="font-semibold text-gray-900">KES {donation.amount.toLocaleString()}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Purpose</span>
                <span className="text-gray-900 capitalize">{donation.purpose?.replace('_', ' ')}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Transaction ID</span>
                <span className="text-gray-900 font-mono text-sm">{donation.transaction_id}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Date</span>
                <span className="text-gray-900">{new Date().toLocaleString()}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Receipt Number</span>
                <span className="text-gray-900 font-mono text-sm">{donation.receipt_number}</span>
              </div>
            </div>
          </div>

          {/* Receipt Actions */}
          <div className="flex flex-wrap gap-3 justify-center mb-6">
            <Button onClick={handleDownloadReceipt} variant="outline">
              <Download className="h-4 w-4 mr-2" />
              Download Receipt
            </Button>
            <Button onClick={handleEmailReceipt} variant="outline">
              <Mail className="h-4 w-4 mr-2" />
              Email Receipt
            </Button>
            <Button onClick={handlePrint} variant="outline">
              <Printer className="h-4 w-4 mr-2" />
              Print
            </Button>
          </div>

          {/* Impact Message */}
          <div className="bg-green-50 rounded-xl p-6 mb-6 text-center">
            <Heart className="h-12 w-12 text-green-600 mx-auto mb-3" />
            <h3 className="text-lg font-semibold text-green-800">Your Impact Matters</h3>
            <p className="text-green-700 mt-2">
              Your donation helps us provide free mental health support to those who need it most.
              Thank you for being part of our mission.
            </p>
          </div>

          {/* Next Steps */}
          <div className="flex flex-col sm:flex-row gap-3">
            <Button onClick={() => navigate('/dashboard')} className="flex-1">
              Go to Dashboard
              <ArrowRight className="h-4 w-4 ml-2" />
            </Button>
            <Button onClick={() => navigate('/donations')} variant="outline" className="flex-1">
              Make Another Donation
            </Button>
          </div>
        </div>

        {/* Footer */}
        <div className="bg-gray-50 px-8 py-4 text-center text-xs text-gray-500">
          <p>This is an official receipt for your donation to Ex-Mind.</p>
          <p className="mt-1">Tax ID: EXM-2024-001</p>
        </div>
      </div>
    </div>
  )
}

export default PaymentSuccessPage