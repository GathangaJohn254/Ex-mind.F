import React, { createContext, useState, useContext, useCallback } from 'react'
import { useMpesa } from '../hooks/useMpesa'
import { toast } from 'react-hot-toast'
//import { PaymentProvider } from './context/PaymentContext'

const PaymentContext = createContext()

export const usePayment = () => {
  const context = useContext(PaymentContext)
  if (!context) {
    throw new Error('usePayment must be used within PaymentProvider')
  }
  return context
}

export const PaymentProvider = ({ children }) => {
  const [activePayment, setActivePayment] = useState(null)
  const [paymentStatus, setPaymentStatus] = useState('idle') // idle, processing, success, failed
  const [paymentResult, setPaymentResult] = useState(null)
  const { initiatePayment, isProcessing } = useMpesa()

  const startPayment = useCallback(async (paymentData) => {
    setActivePayment(paymentData)
    setPaymentStatus('processing')
    
    try {
      const result = await initiatePayment(
        paymentData.amount,
        paymentData.phoneNumber,
        paymentData.donationId
      )
      
      setPaymentResult(result)
      setPaymentStatus('success')
      toast.success('Payment initiated! Check your phone.')
      
      return { success: true, data: result }
    } catch (error) {
      setPaymentStatus('failed')
      setPaymentResult({ error: error.message })
      toast.error(error.message || 'Payment failed')
      return { success: false, error: error.message }
    }
  }, [initiatePayment])

  const resetPayment = useCallback(() => {
    setActivePayment(null)
    setPaymentStatus('idle')
    setPaymentResult(null)
  }, [])

  const value = {
    activePayment,
    paymentStatus,
    paymentResult,
    isProcessing,
    startPayment,
    resetPayment,
    isIdle: paymentStatus === 'idle',
    isProcessing: paymentStatus === 'processing',
    isSuccess: paymentStatus === 'success',
    isFailed: paymentStatus === 'failed',
  }

  return (
    <PaymentContext.Provider value={value}>
      {children}
    </PaymentContext.Provider>
  )
}