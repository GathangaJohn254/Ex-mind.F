import api from './api'

export const mpesaService = {
  initiateSTKPush: async (amount, phoneNumber, accountReference = 'EX-MIND', donationId = null) => {
    const response = await api.post('/mpesa/stkpush', {
      amount,
      phone_number: phoneNumber,
      account_reference: accountReference,
      donation_id: donationId,
    })
    return response.data.data
  },

  queryStatus: async (checkoutRequestId) => {
    const response = await api.get(`/mpesa/status/${checkoutRequestId}`)
    return response.data.data
  },

  simulatePayment: async (amount, phoneNumber) => {
    const response = await api.post('/mpesa/simulate', { amount, phone_number: phoneNumber })
    return response.data
  },
}