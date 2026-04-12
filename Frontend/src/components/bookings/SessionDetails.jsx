import React, { useState } from 'react'
import { formatDateTime } from '../../utils/helpers'
import { Calendar, Clock, Video, Phone, MessageCircle, MapPin, User, AlertCircle, CheckCircle } from 'lucide-react'
import Button from '../common/Button'

const SessionDetails = ({ session, onClose, onCancel }) => {
  const [showCancelConfirm, setShowCancelConfirm] = useState(false)

  const getSessionIcon = (mode) => {
    switch(mode) {
      case 'video': return <Video className="h-5 w-5" />
      case 'voice': return <Phone className="h-5 w-5" />
      case 'chat': return <MessageCircle className="h-5 w-5" />
      case 'in_person': return <MapPin className="h-5 w-5" />
      default: return <Calendar className="h-5 w-5" />
    }
  }

  const getStatusBadge = (status) => {
    switch(status) {
      case 'confirmed':
        return <span className="px-2 py-1 text-xs rounded-full bg-green-100 text-green-800">Confirmed</span>
      case 'pending':
        return <span className="px-2 py-1 text-xs rounded-full bg-yellow-100 text-yellow-800">Pending Confirmation</span>
      case 'completed':
        return <span className="px-2 py-1 text-xs rounded-full bg-blue-100 text-blue-800">Completed</span>
      case 'cancelled':
        return <span className="px-2 py-1 text-xs rounded-full bg-red-100 text-red-800">Cancelled</span>
      default:
        return <span className="px-2 py-1 text-xs rounded-full bg-gray-100 text-gray-800">{status}</span>
    }
  }

  const handleCancel = () => {
    onCancel(session.booking_id)
    onClose()
  }

  return (
    <div className="space-y-6">
      {/* Status Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-3">
          {getSessionIcon(session.session_mode)}
          <span className="font-medium text-gray-900 capitalize">{session.session_type} Session</span>
        </div>
        {getStatusBadge(session.status)}
      </div>

      {/* Date & Time */}
      <div className="bg-gray-50 rounded-lg p-4 space-y-2">
        <div className="flex items-center text-gray-700">
          <Calendar className="h-4 w-4 mr-3 text-gray-400" />
          <span>{formatDateTime(session.scheduled_start, 'EEEE, MMMM dd, yyyy')}</span>
        </div>
        <div className="flex items-center text-gray-700">
          <Clock className="h-4 w-4 mr-3 text-gray-400" />
          <span>{formatDateTime(session.scheduled_start, 'HH:mm')} - {formatDateTime(session.scheduled_end, 'HH:mm')}</span>
        </div>
        <div className="flex items-center text-gray-700">
          <User className="h-4 w-4 mr-3 text-gray-400" />
          <span>{session.duration_minutes} minutes</span>
        </div>
      </div>

      {/* Topics */}
      {session.topics?.length > 0 && (
        <div>
          <h4 className="text-sm font-medium text-gray-700 mb-2">Topics to Discuss</h4>
          <div className="flex flex-wrap gap-2">
            {session.topics.map((topic, idx) => (
              <span key={idx} className="px-2 py-1 bg-gray-100 text-gray-700 text-sm rounded-full">
                {topic}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Meeting Link */}
      {session.status === 'confirmed' && session.meeting_link && (
        <div className="bg-primary-50 border border-primary-200 rounded-lg p-4">
          <div className="flex items-start space-x-3">
            <Video className="h-5 w-5 text-primary-600 mt-0.5" />
            <div className="flex-1">
              <p className="text-sm font-medium text-primary-800">Join Session</p>
              <a
                href={session.meeting_link}
                target="_blank"
                rel="noopener noreferrer"
                className="text-sm text-primary-600 hover:text-primary-700 break-all"
              >
                {session.meeting_link}
              </a>
              {session.meeting_password && (
                <p className="text-sm text-gray-600 mt-1">Password: {session.meeting_password}</p>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Notes */}
      {session.user_notes && (
        <div>
          <h4 className="text-sm font-medium text-gray-700 mb-2">Your Notes</h4>
          <p className="text-sm text-gray-600 bg-gray-50 p-3 rounded-lg">{session.user_notes}</p>
        </div>
      )}

      {/* Action Buttons */}
      <div className="flex space-x-3 pt-4 border-t border-gray-100">
        {session.status === 'pending' && (
          <>
            <Button
              variant="danger"
              onClick={() => setShowCancelConfirm(true)}
              className="flex-1"
            >
              Cancel Request
            </Button>
          </>
        )}
        {session.status === 'confirmed' && session.scheduled_start > new Date() && (
          <Button
            variant="outline"
            onClick={() => setShowCancelConfirm(true)}
            className="flex-1"
          >
            Cancel Session
          </Button>
        )}
        <Button variant="outline" onClick={onClose} className="flex-1">
          Close
        </Button>
      </div>

      {/* Cancel Confirmation Modal */}
      {showCancelConfirm && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl max-w-md w-full p-6">
            <div className="flex items-center space-x-3 text-red-600 mb-4">
              <AlertCircle className="h-6 w-6" />
              <h3 className="text-lg font-semibold">Cancel Session</h3>
            </div>
            <p className="text-gray-600 mb-6">
              Are you sure you want to cancel this session? This action cannot be undone.
            </p>
            <div className="flex space-x-3">
              <Button variant="outline" onClick={() => setShowCancelConfirm(false)} className="flex-1">
                Keep Session
              </Button>
              <Button variant="danger" onClick={handleCancel} className="flex-1">
                Yes, Cancel
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default SessionDetails