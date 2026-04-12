/**
 * M-Pesa Utility Functions
 */

/**
 * Format phone number to M-Pesa required format (254XXXXXXXXX)
 * @param {string} phone - Raw phone number
 * @returns {string} Formatted phone number
 */
export const formatMpesaPhoneNumber = (phone) => {
  if (!phone) return ''
  
  // Remove any non-digit characters
  let cleaned = phone.replace(/\D/g, '')
  
  // Remove leading 0 or +254
  if (cleaned.startsWith('0')) {
    cleaned = '254' + cleaned.slice(1)
  } else if (cleaned.startsWith('254')) {
    cleaned = cleaned
  } else if (cleaned.startsWith('+254')) {
    cleaned = cleaned.slice(1)
  } else if (cleaned.startsWith('7')) {
    cleaned = '254' + cleaned
  }
  
  // Ensure it's exactly 12 digits
  if (cleaned.length !== 12) {
    return null
  }
  
  return cleaned
}

/**
 * Validate M-Pesa phone number
 * @param {string} phone - Phone number to validate
 * @returns {boolean} Whether the phone number is valid
 */
export const isValidMpesaPhone = (phone) => {
  const formatted = formatMpesaPhoneNumber(phone)
  return formatted !== null && /^2547\d{8}$/.test(formatted)
}

/**
 * Format phone number for display
 * @param {string} phone - Phone number
 * @returns {string} Formatted display phone (e.g., 0712 345 678)
 */
export const formatDisplayPhone = (phone) => {
  const formatted = formatMpesaPhoneNumber(phone)
  if (!formatted) return phone
  
  const local = formatted.slice(3)
  return `0${local.slice(0, 3)} ${local.slice(3, 6)} ${local.slice(6, 9)}`
}

/**
 * Get M-Pesa transaction status display text
 * @param {string} status - Transaction status code
 * @returns {string} Human readable status
 */
export const getMpesaStatusText = (status) => {
  const statusMap = {
    '0': 'Success',
    '1': 'Failed',
    '1037': 'Pending',
    '1032': 'Cancelled by User',
    '1001': 'Timeout',
    '1003': 'Invalid Phone Number',
    '1005': 'Insufficient Funds',
    '2001': 'Invalid Amount',
  }
  return statusMap[status] || 'Unknown'
}

/**
 * Check if M-Pesa transaction is successful
 * @param {string} resultCode - M-Pesa result code
 * @returns {boolean}
 */
export const isMpesaSuccess = (resultCode) => {
  return resultCode === '0'
}

/**
 * Generate random transaction ID for testing
 * @returns {string}
 */
export const generateMockTransactionId = () => {
  return `TXN${Date.now()}${Math.random().toString(36).substring(2, 8).toUpperCase()}`
}

/**
 * Mock M-Pesa STK Push Response for testing
 * @param {string} phone - Phone number
 * @param {number} amount - Amount
 * @returns {object}
 */
export const mockMpesaResponse = (phone, amount) => {
  return {
    success: true,
    checkout_request_id: `ws_CO_${Date.now()}`,
    merchant_request_id: `MERCH_${Date.now()}`,
    response_description: 'Success. Request accepted for processing',
    customer_message: 'Please check your phone to complete the transaction',
  }
}

/**
 * Get M-Pesa Help Text
 * @returns {string}
 */
export const getMpesaHelpText = () => {
  return `You will receive a prompt on your phone to enter your M-Pesa PIN.
  
  Steps:
  1. Check your phone for the STK push prompt
  2. Enter your M-Pesa PIN
  3. Confirm the payment
  4. You'll receive a confirmation SMS
  
  If you don't receive the prompt, make sure your phone number is correct and you have sufficient balance.`
}

/**
 * M-Pesa Transaction Timeout (milliseconds)
 */
export const MPESA_TIMEOUT = 60000 // 60 seconds

/**
 * M-Pesa Polling Interval (milliseconds)
 */
export const MPESA_POLL_INTERVAL = 3000 // 3 seconds