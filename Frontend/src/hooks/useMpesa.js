import { useState } from 'react'
import { mpesaService } from '../services/mpesa'
import { toast } from 'react-hot-toast'

export const useMpesa = () => {
  const [isProcessing, setIsProcessing] = useState(false)
  const [checkoutId, setCheckoutId] = useState(null)

  const initiatePayment = async (amount, phoneNumber, donationId = null) => {
    setIsProcessing(true)
    try {
      const response = await mpesaService.initiateSTKPush(amount, phoneNumber, 'EX-MIND', donationId)
      setCheckoutId(response.checkout_request_id)
      
      // Poll for payment status
      pollPaymentStatus(response.checkout_request_id)
      
      toast.success('Payment initiated. Check your phone to complete payment.')
      return response
    } catch (error) {
      toast.error(error.response?.data?.message || 'Failed to initiate payment')
      throw error
    } finally {
      setIsProcessing(false)
    }
  }

  const pollPaymentStatus = async (checkoutRequestId, maxAttempts = 30, interval = 2000) => {
    let attempts = 0
    
    const poll = setInterval(async () => {
      attempts++
      try {
        const status = await mpesaService.queryStatus(checkoutRequestId)
        if (status.result_code === '0') {
          clearInterval(poll)
          toast.success('Payment successful!')
          return { success: true }
        } else if (status.result_code !== '1037') { // 1037 = pending
          clearInterval(poll)
          toast.error('Payment failed: ' + status.result_desc)
          return { success: false }
        }
      } catch (error) {
        console.error('Status check error:', error)
      }
      
      if (attempts >= maxAttempts) {
        clearInterval(poll)
        toast.error('Payment timeout. Please check your transaction status later.')
      }
    }, interval)
  }

  const simulatePayment = async (amount, phoneNumber) => {
    setIsProcessing(true)
    try {
      const response = await mpesaService.simulatePayment(amount, phoneNumber)
      toast.success('Simulated payment successful!')
      return response
    } catch (error) {
      toast.error('Simulation failed')
      throw error
    } finally {
      setIsProcessing(false)
    }
  }

  return {
    initiatePayment,
    simulatePayment,
    isProcessing,
    checkoutId,
  }
}