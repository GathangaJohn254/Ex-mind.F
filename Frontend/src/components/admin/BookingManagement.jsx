import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { adminService } from '../../services/admin'
import { Calendar, Clock, Video, Phone, MessageCircle, CheckCircle, XCircle, AlertCircle } from 'lucide-react'
import { formatDateTime } from '../../utils/helpers'
import Modal from '../common/Modal'
import Button from '../common/Button'

const BookingManagement = () => {
  const [selectedBooking, setSelectedBooking] = useState(null)
  const [showModal, setShowModal] = useState(false)
  const queryClient = useQueryClient()

  const { data: stats, isLoading } = useQuery('bookingStats', () => adminService.getDashboardStats())

  const cancelBookingMutation = useMutation(
    (bookingId) => adminService.manageBooking(bookingId, 'cancel'),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('bookingStats')
        toast.success('Booking cancelled')
        setShowModal(false)
      },
    }
  )

  const getSessionIcon = (mode) => {
    switch(mode) {
      case 'video': return <Video className="h-4 w-4" />
      case 'voice': return <Phone className="h-4 w-4" />
      case 'chat': return <MessageCircle className="h-4 w-4" />
      default: return <Calendar className="h-4 w-4" />
    }
  }

  const getStatusBadge = (status) => {
    switch(status) {
      case 'confirmed':
        return <span className="px-2 py-1 text-xs rounded-full bg-green-100 text-green-800 flex items-center"><CheckCircle className="h-3 w-3 mr-1" />Confirmed</span>
      case 'pending':
        return <span className="px-2 py-1 text-xs rounded-full bg-yellow-100 text-yellow-800 flex items-center"><AlertCircle className="h-3 w-3 mr-1" />Pending</span>
      case 'completed':
        return <span className="px-2 py-1 text-xs rounded-full bg-blue-100 text-blue-800 flex items-center"><CheckCircle className="h-3 w-3 mr-1" />Completed</span>
      case 'cancelled':
        return <span className="px-2 py-1 text-xs rounded-full bg-red-100 text-red-800 flex items-center"><XCircle className="h-3 w-3 mr-1" />Cancelled</span>
      default:
        return <span className="px-2 py-1 text-xs rounded-full bg-gray-100 text-gray-800">{status}</span>
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-900">Booking Management</h2>
        <div className="text-sm text-gray-500">
          Total Bookings: {stats?.bookings?.total || 0}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <p className="text-sm text-gray-500">Today's Sessions</p>
          <p className="text-2xl font-bold text-gray-900">{stats?.bookings?.today || 0}</p>
        </div>
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <p className="text-sm text-gray-500">Completed Sessions</p>
          <p className="text-2xl font-bold text-gray-900">{stats?.bookings?.completed || 0}</p>
        </div>
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <p className="text-sm text-gray-500">Cancelled Sessions</p>
          <p className="text-2xl font-bold text-gray-900">{stats?.bookings?.cancelled || 0}</p>
        </div>
      </div>

      <div className="bg-white rounded-xl overflow-hidden border border-gray-100">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Session</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Date & Time</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
              <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {/* Sample data - would come from API */}
            <tr className="hover:bg-gray-50">
              <td className="px-6 py-4">
                <div className="flex items-center space-x-3">
                  {getSessionIcon('video')}
                  <div>
                    <div className="text-sm font-medium text-gray-900">Initial Consultation</div>
                    <div className="text-xs text-gray-500">John Doe with Mary Wanjiku</div>
                  </div>
                </div>
              </td>
              <td className="px-6 py-4 text-sm text-gray-600">
                <div className="flex items-center space-x-1">
                  <Calendar className="h-3 w-3" />
                  <span>Mar 15, 2024</span>
                </div>
                <div className="flex items-center space-x-1 mt-1">
                  <Clock className="h-3 w-3" />
                  <span>14:30</span>
                </div>
               </td>
              <td className="px-6 py-4">{getStatusBadge('confirmed')}</td>
              <td className="px-6 py-4 text-right">
                <button className="text-blue-600 hover:text-blue-800 text-sm mr-3">View</button>
                <button className="text-red-600 hover:text-red-800 text-sm">Cancel</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default BookingManagement