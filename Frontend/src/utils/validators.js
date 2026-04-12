export const validateEmail = (email) => {
  const regex = /^[^\s@]+@([^\s@]+\.)+[^\s@]+$/
  if (!email) return 'Email is required'
  if (!regex.test(email)) return 'Invalid email address'
  return null
}

export const validatePassword = (password) => {
  if (!password) return 'Password is required'
  if (password.length < 8) return 'Password must be at least 8 characters'
  if (!/[A-Z]/.test(password)) return 'Password must contain at least one uppercase letter'
  if (!/[a-z]/.test(password)) return 'Password must contain at least one lowercase letter'
  if (!/[0-9]/.test(password)) return 'Password must contain at least one number'
  if (!/[!@#$%^&*(),.?":{}|<>]/.test(password)) {
    return 'Password must contain at least one special character'
  }
  return null
}

export const validateName = (name, field = 'Name') => {
  if (!name) return `${field} is required`
  if (name.length < 2) return `${field} must be at least 2 characters`
  if (name.length > 100) return `${field} must be less than 100 characters`
  if (!/^[a-zA-Z\s\-\']+$/.test(name)) {
    return `${field} can only contain letters, spaces, hyphens, and apostrophes`
  }
  return null
}

export const validatePhone = (phone) => {
  if (!phone) return null
  const regex = /^(?:0|\+?254)7\d{8}$/
  if (!regex.test(phone.replace(/\s/g, ''))) {
    return 'Invalid Kenyan phone number'
  }
  return null
}

export const validateAmount = (amount, min = 10, max = 150000) => {
  if (!amount) return 'Amount is required'
  const num = parseFloat(amount)
  if (isNaN(num)) return 'Invalid amount'
  if (num < min) return `Minimum amount is ${min} KES`
  if (num > max) return `Maximum amount is ${max} KES`
  return null
}

export const validateDate = (date) => {
  if (!date) return null
  const dateObj = new Date(date)
  if (isNaN(dateObj.getTime())) return 'Invalid date'
  return null
}

export const validateFutureDate = (date) => {
  const error = validateDate(date)
  if (error) return error
  
  const dateObj = new Date(date)
  const now = new Date()
  if (dateObj <= now) return 'Date must be in the future'
  return null
}

export const validateBookingTime = (date) => {
  const error = validateFutureDate(date)
  if (error) return error
  
  const dateObj = new Date(date)
  const now = new Date()
  const hoursFromNow = (dateObj - now) / (1000 * 60 * 60)
  if (hoursFromNow < 1) return 'Booking must be at least 1 hour in advance'
  if (hoursFromNow > 30 * 24) return 'Booking cannot be more than 30 days in advance'
  return null
}

export const validateUrl = (url) => {
  if (!url) return null
  const regex = /^(https?:\/\/)?([\da-z.-]+)\.([a-z.]{2,6})([/\w .-]*)*\/?$/
  if (!regex.test(url)) return 'Invalid URL'
  return null
}

export const validateRating = (rating) => {
  if (!rating && rating !== 0) return null
  const num = parseInt(rating)
  if (isNaN(num)) return 'Invalid rating'
  if (num < 1 || num > 5) return 'Rating must be between 1 and 5'
  return null
}