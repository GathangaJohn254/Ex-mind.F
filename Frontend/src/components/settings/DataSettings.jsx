import React, { useState } from 'react'
import { Database, Download, Trash2, AlertCircle, CheckCircle } from 'lucide-react'
import Button from '../common/Button'
import { userService } from '../../services/user'
import { toast } from 'react-hot-toast'

const DataSettings = () => {
  const [isExporting, setIsExporting] = useState(false)
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false)

  const handleExportData = async () => {
    setIsExporting(true)
    try {
      const blob = await userService.exportData()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `exmind_data_export_${new Date().toISOString().split('T')[0]}.json`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      window.URL.revokeObjectURL(url)
      toast.success('Data exported successfully')
    } catch (error) {
      toast.error('Failed to export data')
    } finally {
      setIsExporting(false)
    }
  }

  const handleDeleteAccount = async () => {
    try {
      await userService.deleteAccount()
      toast.success('Account deleted. Redirecting...')
      setTimeout(() => {
        window.location.href = '/login'
      }, 2000)
    } catch (error) {
      toast.error('Failed to delete account')
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-semibold text-gray-900 flex items-center">
          <Database className="h-5 w-5 mr-2 text-primary-600" />
          Data Management
        </h3>
        <p className="text-sm text-gray-500 mt-1">Control your data and account</p>
      </div>

      {/* Export Data */}
      <div className="border border-gray-200 rounded-xl p-4">
        <div className="flex items-start justify-between">
          <div>
            <h4 className="font-medium text-gray-900">Export Your Data</h4>
            <p className="text-sm text-gray-500 mt-1">
              Download a copy of all your personal data in JSON format
            </p>
          </div>
          <Button onClick={handleExportData} loading={isExporting} variant="outline">
            <Download className="h-4 w-4 mr-2" />
            Export Data
          </Button>
        </div>
      </div>

      {/* Delete Account */}
      <div className="border border-red-200 rounded-xl p-4 bg-red-50">
        <div className="flex items-start justify-between">
          <div>
            <div className="flex items-center space-x-2">
              <AlertCircle className="h-5 w-5 text-red-600" />
              <h4 className="font-medium text-red-800">Delete Account</h4>
            </div>
            <p className="text-sm text-red-600 mt-1">
              Permanently delete your account and all associated data. This action cannot be undone.
            </p>
          </div>
          <Button
            variant="danger"
            onClick={() => setShowDeleteConfirm(true)}
          >
            <Trash2 className="h-4 w-4 mr-2" />
            Delete Account
          </Button>
        </div>
      </div>

      {/* Delete Confirmation Modal */}
      {showDeleteConfirm && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl max-w-md w-full p-6">
            <div className="flex items-center space-x-3 text-red-600 mb-4">
              <AlertCircle className="h-6 w-6" />
              <h3 className="text-lg font-semibold">Delete Account</h3>
            </div>
            <p className="text-gray-600 mb-4">
              Are you sure you want to delete your account? This action is permanent and cannot be undone.
              All your data will be permanently removed.
            </p>
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3 mb-4">
              <p className="text-sm text-yellow-800">
                ⚠️ This will delete all your mood entries, journal entries, check-ins, and personal information.
              </p>
            </div>
            <div className="flex space-x-3">
              <Button variant="outline" onClick={() => setShowDeleteConfirm(false)} className="flex-1">
                Cancel
              </Button>
              <Button variant="danger" onClick={handleDeleteAccount} className="flex-1">
                Yes, Delete My Account
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default DataSettings