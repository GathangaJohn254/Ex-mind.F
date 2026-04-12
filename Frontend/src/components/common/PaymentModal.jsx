import React, { useState } from 'react'
import { useMpesa } from '../../hooks/useMpesa'
import { formatCurrency } from '../../utils/helpers'
import { CheckCircle, XCircle, Loader2 } from 'lucide-react'
import Modal from './Modal'
import Button from './Button'

const PaymentModal = ({ isOpen, onClose, onSuccess, donation }) => {
  const { initiatePayment, isProcessing } = useMpesa()
  const [status, setStatus] = useState('pending') // pending, processing, success, failed
  const [checkoutId, setCheckoutId] = useState(null)

  const handlePayment = async () => {
    setStatus('processing')
    try {
      const result = await initiatePayment(
        donation.amount,
        donation.phone_number,
        donation.donation_id
      )
      setCheckoutId(result.checkout_request_id)
      
      // Wait for callback (simplified - in production, poll or use webhook)
      setTimeout(() => {
        setStatus('success')
        onSuccess?.()
      }, 5000)
    } catch (error) {
      setStatus('failed')
    }
  }

  const handleRetry = () => {
    setStatus('pending')
    handlePayment()
  }

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Complete Your Donation">
      <div className="space-y-6">
        {/* Donation Summary */}
        <div className="bg-gray-50 rounded-lg p-4">
          <p className="text-sm text-gray-600">Donation Amount</p>
          <p className="text-2xl font-bold text-gray-900">{formatCurrency(donation?.amount)}</p>
          <p className="text-sm text-gray-600 mt-2">Purpose: {donation?.purpose}</p>
        </div>

        {status === 'pending' && (
          <>
            <div className="bg-blue-50 rounded-lg p-4">
              <p className="text-sm text-blue-800">
                You will receive a payment prompt on your phone. Follow the instructions to complete the payment.
              </p>
            </div>
            <div className="flex space-x-3">
              <Button variant="outline" onClick={onClose} className="flex-1">
                Cancel
              </Button>
              <Button onClick={handlePayment} loading={isProcessing} className="flex-1">
                Pay Now
              </Button>
            </div>
          </>
        )}

        {status === 'processing' && (
          <div className="text-center py-8">
            <Loader2 className="h-12 w-12 animate-spin text-primary-600 mx-auto mb-4" />
            <p className="text-gray-600">Processing your payment...</p>
            <p className="text-sm text-gray-500 mt-2">Please check your phone for the M-Pesa prompt</p>
          </div>
        )}

        {status === 'success' && (
          <div className="text-center py-8">
            <CheckCircle className="h-12 w-12 text-green-600 mx-auto mb-4" />
            <p className="text-lg font-medium text-gray-900">Payment Successful!</p>
            <p className="text-gray-600 mt-2">Thank you for your donation.</p>
            <Button onClick={onClose} className="mt-6">
              Close
            </Button>
          </div>
        )}

        {status === 'failed' && (
          <div className="text-center py-8">
            <XCircle className="h-12 w-12 text-red-600 mx-auto mb-4" />
            <p className="text-lg font-medium text-gray-900">Payment Failed</p>
            <p className="text-gray-600 mt-2">There was an issue processing your payment.</p>
            <div className="flex space-x-3 mt-6">
              <Button variant="outline" onClick={onClose}>
                Cancel
              </Button>
              <Button onClick={handleRetry}>
                Try Again
              </Button>
            </div>
          </div>
        )}
      </div>
    </Modal>
  )
}

export default PaymentModal