import React from 'react'
import { Download, Printer, Mail, CheckCircle } from 'lucide-react'
import { formatCurrency, formatDateTime } from '../../utils/helpers'

const DonationReceipt = ({ donation, onDownload, onPrint, onEmail }) => {
  return (
    <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
      <div className="text-center mb-6">
        <CheckCircle className="h-12 w-12 text-green-600 mx-auto mb-2" />
        <h2 className="text-xl font-bold text-gray-900">Thank You for Your Donation!</h2>
        <p className="text-gray-600">Your support makes a difference</p>
      </div>

      <div className="border-t border-b border-gray-200 py-4 my-4">
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div>
            <p className="text-gray-500">Receipt Number</p>
            <p className="font-medium text-gray-900">{donation?.receipt_number}</p>
          </div>
          <div>
            <p className="text-gray-500">Date</p>
            <p className="font-medium text-gray-900">{formatDateTime(donation?.created_at)}</p>
          </div>
          <div>
            <p className="text-gray-500">Amount</p>
            <p className="text-xl font-bold text-primary-600">{formatCurrency(donation?.amount)}</p>
          </div>
          <div>
            <p className="text-gray-500">Transaction ID</p>
            <p className="font-medium text-gray-900">{donation?.transaction_id}</p>
          </div>
          <div>
            <p className="text-gray-500">Purpose</p>
            <p className="font-medium text-gray-900 capitalize">{donation?.purpose?.replace('_', ' ')}</p>
          </div>
          <div>
            <p className="text-gray-500">Payment Method</p>
            <p className="font-medium text-gray-900">M-Pesa</p>
          </div>
        </div>
      </div>

      <div className="mb-6">
        <p className="text-sm text-gray-600">
          This donation was made to support Ex-Mind's mission of providing free mental health support to those in need.
          Your generosity helps us reach more people and save lives.
        </p>
      </div>

      <div className="flex justify-center space-x-3">
        <button
          onClick={onDownload}
          className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors flex items-center"
        >
          <Download className="h-4 w-4 mr-2" />
          Download PDF
        </button>
        <button
          onClick={onPrint}
          className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors flex items-center"
        >
          <Printer className="h-4 w-4 mr-2" />
          Print
        </button>
        <button
          onClick={onEmail}
          className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors flex items-center"
        >
          <Mail className="h-4 w-4 mr-2" />
          Email Receipt
        </button>
      </div>

      <div className="mt-6 text-center text-xs text-gray-400">
        <p>Ex-Mind is a registered non-profit organization</p>
        <p>Tax ID: EXM-2024-001</p>
      </div>
    </div>
  )
}

export default DonationReceipt