import React, { useState, useEffect } from 'react'
import { Loader2, CheckCircle, XCircle, Phone, Clock } from 'lucide-react'
import { useMpesa } from '../../hooks/useMpesa'
import { formatCurrency } from '../../utils/helpers'
import Modal from '../common/Modal'
import Button from '../common/Button'

const MpesaPayment = ({ isOpen, onClose, donation, onSuccess }) => {
  const [status, setStatus] = useState('pending') // pending, processing, success, failed
  const [checkoutId, setCheckoutId] = useState(null)
  const [errorMessage, setErrorMessage] = useState('')
  const { initiatePayment, isProcessing, queryStatus } = useMpesa()

  useEffect(() => {
    if (donation && isOpen) {
      processPayment()
    }
  }, [donation, isOpen])

  const processPayment = async () => {
    setStatus('processing')
    try {
      const result = await initiatePayment(
        donation.amount,
        donation.phone_number,
        donation.donation_id
      )
      setCheckoutId(result.checkout_request_id)
      
      // Poll for payment status
      pollPaymentStatus(result.checkout_request_id)
    } catch (error) {
      setStatus('failed')
      setErrorMessage(error.response?.data?.message || 'Payment initiation failed')
    }
  }

  const pollPaymentStatus = async (checkoutId, attempts = 0, maxAttempts = 30) => {
    if (attempts >= maxAttempts) {
      setStatus('failed')
      setErrorMessage('Payment timeout. Please check your transaction status later.')
      return
    }

    try {
      const status = await queryStatus(checkoutId)
      if (status.result_code === '0') {
        setStatus('success')
        onSuccess?.()
      } else if (status.result_code === '1037') {
        // Still pending, continue polling
        setTimeout(() => pollPaymentStatus(checkoutId, attempts + 1), 2000)
      } else {
        setStatus('failed')
        setErrorMessage(status.result_desc || 'Payment failed')
      }
    } catch (error) {
      setTimeout(() => pollPaymentStatus(checkoutId, attempts + 1), 2000)
    }
  }

  const handleRetry = () => {
    setStatus('pending')
    setErrorMessage('')
    processPayment()
  }

  const handleClose = () => {
    if (status !== 'processing') {
      onClose()
    }
  }

  return (
    <Modal isOpen={isOpen} onClose={handleClose} title="Complete Your Donation">
      <div className="space-y-6">
        {/* Donation Summary */}
        <div className="bg-gray-50 rounded-lg p-4">
          <p className="text-sm text-gray-600">Donation Amount</p>
          <p className="text-2xl font-bold text-gray-900">{formatCurrency(donation?.amount)}</p>
          <p className="text-sm text-gray-600 mt-2">Purpose: {donation?.purpose?.replace('_', ' ')}</p>
          <div className="flex items-center text-sm text-gray-500 mt-2">
            <Phone className="h-3 w-3 mr-1" />
            {donation?.phone_number}
          </div>
        </div>

        {/* Payment Status */}
        {status === 'pending' && (
          <div className="text-center py-8">
            <Button onClick={processPayment} loading={isProcessing} className="w-full">
              Pay with M-Pesa
            </Button>
            <p className="text-xs text-gray-500 mt-3">
              You'll receive a prompt on your phone to complete payment
            </p>
          </div>
        )}

        {status === 'processing' && (
          <div className="text-center py-8">
            <Loader2 className="h-12 w-12 animate-spin text-primary-600 mx-auto mb-4" />
            <p className="text-gray-600">Waiting for payment confirmation...</p>
            <div className="flex items-center justify-center text-sm text-gray-500 mt-2">
              <Clock className="h-4 w-4 mr-1" />
              Please check your phone for the M-Pesa prompt
            </div>
          </div>
        )}

        {status === 'success' && (
          <div className="text-center py-8">
            <CheckCircle className="h-12 w-12 text-green-600 mx-auto mb-4" />
            <p className="text-lg font-medium text-gray-900">Payment Successful!</p>
            <p className="text-gray-600 mt-2">Thank you for your donation.</p>
            <p className="text-sm text-gray-500 mt-4">
              A receipt has been sent to your email
            </p>
            <Button onClick={onClose} className="mt-6">
              Close
            </Button>
          </div>
        )}

        {status === 'failed' && (
          <div className="text-center py-8">
            <XCircle className="h-12 w-12 text-red-600 mx-auto mb-4" />
            <p className="text-lg font-medium text-gray-900">Payment Failed</p>
            <p className="text-gray-600 mt-2">{errorMessage || 'There was an issue processing your payment.'}</p>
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

        {/* Help Text */}
        {status === 'pending' && (
          <div className="bg-blue-50 rounded-lg p-4">
            <p className="text-sm text-blue-800 font-medium">How it works:</p>
            <ol className="text-xs text-blue-700 mt-2 space-y-1 list-decimal list-inside">
              <li>Click "Pay with M-Pesa"</li>
              <li>You'll receive a prompt on your phone</li>
              <li>Enter your M-Pesa PIN to complete payment</li>
              <li>Wait for confirmation</li>
            </ol>
          </div>
        )}
      </div>
    </Modal>
  )
}

export default MpesaPayment