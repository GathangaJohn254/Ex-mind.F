import React, { createContext, useState, useEffect, useContext } from 'react'
import { useNavigate } from 'react-router-dom'
import { authService } from '../services/auth'
import { STORAGE_KEYS } from '../utils/constants'

const AuthContext = createContext()

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider')
  }
  return context
}

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const navigate = useNavigate()

  useEffect(() => {
    checkAuth()
  }, [])

  const checkAuth = async () => {
    const token = localStorage.getItem(STORAGE_KEYS.TOKEN)
    if (token) {
      try {
        const userData = await authService.getCurrentUser()
        setUser(userData)
      } catch (err) {
        logout()
      }
    }
    setLoading(false)
  }

  const login = async (email, password) => {
    setError(null)
    try {
      const response = await authService.login(email, password)
      setUser(response.user)
      localStorage.setItem(STORAGE_KEYS.TOKEN, response.tokens.access_token)
      localStorage.setItem(STORAGE_KEYS.REFRESH_TOKEN, response.tokens.refresh_token)
      navigate('/dashboard')
      return { success: true }
    } catch (err) {
      setError(err.response?.data?.message || 'Login failed')
      return { success: false, error: err.response?.data?.message }
    }
  }

  const register = async (userData) => {
    setError(null)
    try {
      const response = await authService.register(userData)
      setUser(response.user)
      localStorage.setItem(STORAGE_KEYS.TOKEN, response.tokens.access_token)
      localStorage.setItem(STORAGE_KEYS.REFRESH_TOKEN, response.tokens.refresh_token)
      navigate('/dashboard')
      return { success: true }
    } catch (err) {
      setError(err.response?.data?.message || 'Registration failed')
      return { success: false, error: err.response?.data?.message }
    }
  }

  const logout = () => {
    authService.logout()
    setUser(null)
    localStorage.removeItem(STORAGE_KEYS.TOKEN)
    localStorage.removeItem(STORAGE_KEYS.REFRESH_TOKEN)
    localStorage.removeItem(STORAGE_KEYS.USER)
    navigate('/login')
  }

  const updateUser = (userData) => {
    setUser(prev => ({ ...prev, ...userData }))
  }

  const value = {
    user,
    loading,
    error,
    login,
    register,
    logout,
    updateUser,
    isAuthenticated: !!user,
    isAdmin: user?.is_admin || false,
    isVolunteer: user?.is_volunteer || false,
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}
// Export the context itself
export { AuthContext };