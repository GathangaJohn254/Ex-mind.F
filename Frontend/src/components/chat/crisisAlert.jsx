import React from 'react'
import { AlertTriangle, Phone, MessageCircle, X } from 'lucide-react'
import Modal from '../common/Modal'
import Button from '../common/Button'

const CrisisAlert = ({ isOpen, onClose, onHandoff, data }) => {
  const handleCall = () => {
    window.location.href = 'tel:+254722178177'
  }

  const handleChat = () => {
    onHandoff?.()
    onClose?.()
  }

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Crisis Support Available" size="lg">
      <div className="space-y-6">
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex items-start space-x-3">
            <AlertTriangle className="h-6 w-6 text-red-600 flex-shrink-0" />
            <div>
              <h3 className="font-semibold text-red-800">We're here to help</h3>
              <p className="text-sm text-red-700 mt-1">
                {data?.message || "You're not alone. Support is available 24/7."}
              </p>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <button
            onClick={handleCall}
            className="flex items-center justify-center space-x-3 p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
          >
            <Phone className="h-6 w-6 text-primary-600" />
            <div className="text-left">
              <p className="font-medium text-gray-900">Call for Support</p>
              <p className="text-sm text-gray-500">Talk to a trained volunteer</p>
            </div>
          </button>

          <button
            onClick={handleChat}
            className="flex items-center justify-center space-x-3 p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
          >
            <MessageCircle className="h-6 w-6 text-primary-600" />
            <div className="text-left">
              <p className="font-medium text-gray-900">Chat with Volunteer</p>
              <p className="text-sm text-gray-500">Get immediate support</p>
            </div>
          </button>
        </div>

        <div className="bg-gray-50 rounded-lg p-4">
          <p className="text-sm text-gray-600 font-medium">Other Resources:</p>
          <ul className="mt-2 space-y-1 text-sm text-gray-500">
            <li>📞 Befrienders Kenya: <span className="font-medium">0722 178 177</span></li>
            <li>📞 Kenya Red Cross: <span className="font-medium">1199</span></li>
            <li>📞 Emergency Services: <span className="font-medium">999</span></li>
          </ul>
        </div>

        <div className="flex justify-end">
          <Button variant="outline" onClick={onClose}>
            Close
          </Button>
        </div>
      </div>
    </Modal>
  )
}

export default CrisisAlert