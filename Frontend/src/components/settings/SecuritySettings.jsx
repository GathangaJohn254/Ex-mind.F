import React, { useState } from 'react'
import { Shield, Lock, Eye, EyeOff, Save, CheckCircle } from 'lucide-react'
import Button from '../common/Button'
import { authService } from '../../services/auth'
import { toast } from 'react-hot-toast'

const SecuritySettings = () => {
  const [showCurrentPassword, setShowCurrentPassword] = useState(false)
  const [showNewPassword, setShowNewPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)
  const [formData, setFormData] = useState({
    current_password: '',
    new_password: '',
    confirm_password: '',
  })
  const [errors, setErrors] = useState({})
  const [isLoading, setIsLoading] = useState(false)

  const validateForm = () => {
    const newErrors = {}
    if (!formData.current_password) newErrors.current_password = 'Current password is required'
    if (!formData.new_password) newErrors.new_password = 'New password is required'
    if (formData.new_password.length < 8) newErrors.new_password = 'Password must be at least 8 characters'
    if (!/[A-Z]/.test(formData.new_password)) newErrors.new_password = 'Must contain at least one uppercase letter'
    if (!/[a-z]/.test(formData.new_password)) newErrors.new_password = 'Must contain at least one lowercase letter'
    if (!/[0-9]/.test(formData.new_password)) newErrors.new_password = 'Must contain at least one number'
    if (!/[!@#$%^&*(),.?":{}|<>]/.test(formData.new_password)) {
      newErrors.new_password = 'Must contain at least one special character'
    }
    if (formData.new_password !== formData.confirm_password) {
      newErrors.confirm_password = 'Passwords do not match'
    }
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!validateForm()) return

    setIsLoading(true)
    try {
      await authService.changePassword(formData.current_password, formData.new_password)
      toast.success('Password changed successfully')
      setFormData({
        current_password: '',
        new_password: '',
        confirm_password: '',
      })
    } catch (error) {
      toast.error(error.response?.data?.message || 'Failed to change password')
    } finally {
      setIsLoading(false)
    }
  }

  const passwordStrength = () => {
    const password = formData.new_password
    if (!password) return { score: 0, label: 'No password', color: 'bg-gray-200' }
    
    let score = 0
    if (password.length >= 8) score++
    if (/[A-Z]/.test(password)) score++
    if (/[a-z]/.test(password)) score++
    if (/[0-9]/.test(password)) score++
    if (/[!@#$%^&*(),.?":{}|<>]/.test(password)) score++
    
    if (score <= 2) return { score, label: 'Weak', color: 'bg-red-500', width: '20%' }
    if (score <= 3) return { score, label: 'Fair', color: 'bg-yellow-500', width: '40%' }
    if (score <= 4) return { score, label: 'Good', color: 'bg-blue-500', width: '60%' }
    return { score, label: 'Strong', color: 'bg-green-500', width: '100%' }
  }

  const strength = passwordStrength()

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-semibold text-gray-900 flex items-center">
          <Shield className="h-5 w-5 mr-2 text-primary-600" />
          Security Settings
        </h3>
        <p className="text-sm text-gray-500 mt-1">Manage your password and security preferences</p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        {/* Current Password */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Current Password</label>
          <div className="relative">
            <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              type={showCurrentPassword ? 'text' : 'password'}
              value={formData.current_password}
              onChange={(e) => setFormData({ ...formData, current_password: e.target.value })}
              className={`w-full pl-10 pr-10 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 ${
                errors.current_password ? 'border-red-500' : 'border-gray-300'
              }`}
            />
            <button
              type="button"
              onClick={() => setShowCurrentPassword(!showCurrentPassword)}
              className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600"
            >
              {showCurrentPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
            </button>
          </div>
          {errors.current_password && <p className="mt-1 text-sm text-red-600">{errors.current_password}</p>}
        </div>

        {/* New Password */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">New Password</label>
          <div className="relative">
            <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              type={showNewPassword ? 'text' : 'password'}
              value={formData.new_password}
              onChange={(e) => setFormData({ ...formData, new_password: e.target.value })}
              className={`w-full pl-10 pr-10 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 ${
                errors.new_password ? 'border-red-500' : 'border-gray-300'
              }`}
            />
            <button
              type="button"
              onClick={() => setShowNewPassword(!showNewPassword)}
              className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600"
            >
              {showNewPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
            </button>
          </div>
          {formData.new_password && (
            <div className="mt-2">
              <div className="flex items-center justify-between text-xs mb-1">
                <span className="text-gray-500">Password strength:</span>
                <span className={`font-medium ${
                  strength.label === 'Strong' ? 'text-green-600' :
                  strength.label === 'Good' ? 'text-blue-600' :
                  strength.label === 'Fair' ? 'text-yellow-600' :
                  'text-red-600'
                }`}>{strength.label}</span>
              </div>
              <div className="h-1.5 bg-gray-200 rounded-full overflow-hidden">
                <div className={`h-full ${strength.color} rounded-full transition-all`} style={{ width: strength.width }} />
              </div>
            </div>
          )}
          {errors.new_password && <p className="mt-1 text-sm text-red-600">{errors.new_password}</p>}
        </div>

        {/* Confirm Password */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Confirm New Password</label>
          <div className="relative">
            <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              type={showConfirmPassword ? 'text' : 'password'}
              value={formData.confirm_password}
              onChange={(e) => setFormData({ ...formData, confirm_password: e.target.value })}
              className={`w-full pl-10 pr-10 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 ${
                errors.confirm_password ? 'border-red-500' : 'border-gray-300'
              }`}
            />
            <button
              type="button"
              onClick={() => setShowConfirmPassword(!showConfirmPassword)}
              className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600"
            >
              {showConfirmPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
            </button>
          </div>
          {errors.confirm_password && <p className="mt-1 text-sm text-red-600">{errors.confirm_password}</p>}
        </div>

        {/* Password Requirements */}
        <div className="bg-gray-50 rounded-lg p-3">
          <p className="text-xs font-medium text-gray-700 mb-2">Password requirements:</p>
          <ul className="space-y-1 text-xs text-gray-500">
            <li className="flex items-center">
              {formData.new_password.length >= 8 ? <CheckCircle className="h-3 w-3 text-green-500 mr-1" /> : <div className="w-3 h-3 mr-1" />}
              At least 8 characters
            </li>
            <li className="flex items-center">
              {/[A-Z]/.test(formData.new_password) ? <CheckCircle className="h-3 w-3 text-green-500 mr-1" /> : <div className="w-3 h-3 mr-1" />}
              One uppercase letter
            </li>
            <li className="flex items-center">
              {/[a-z]/.test(formData.new_password) ? <CheckCircle className="h-3 w-3 text-green-500 mr-1" /> : <div className="w-3 h-3 mr-1" />}
              One lowercase letter
            </li>
            <li className="flex items-center">
              {/[0-9]/.test(formData.new_password) ? <CheckCircle className="h-3 w-3 text-green-500 mr-1" /> : <div className="w-3 h-3 mr-1" />}
              One number
            </li>
            <li className="flex items-center">
              {/[!@#$%^&*(),.?":{}|<>]/.test(formData.new_password) ? <CheckCircle className="h-3 w-3 text-green-500 mr-1" /> : <div className="w-3 h-3 mr-1" />}
              One special character
            </li>
          </ul>
        </div>

        <Button type="submit" loading={isLoading} className="w-full">
          <Save className="h-4 w-4 mr-2" />
          Change Password
        </Button>
      </form>

      {/* Two-Factor Authentication (Placeholder) */}
      <div className="border border-gray-200 rounded-xl p-4 mt-6">
        <div className="flex items-start justify-between">
          <div>
            <h4 className="font-medium text-gray-900">Two-Factor Authentication</h4>
            <p className="text-sm text-gray-500 mt-1">
              Add an extra layer of security to your account
            </p>
          </div>
          <button className="px-3 py-1 text-sm bg-gray-100 text-gray-600 rounded-lg hover:bg-gray-200 transition-colors">
            Coming Soon
          </button>
        </div>
      </div>
    </div>
  )
}

export default SecuritySettings