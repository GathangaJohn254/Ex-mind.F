import React, { useState } from 'react'
import { AlertTriangle, Clock, User, Phone, Mail, CheckCircle, XCircle, AlertCircle } from 'lucide-react'
import { formatRelativeTime } from '../../utils/helpers'
import Button from '../common/Button'
import Modal from '../common/Modal'

const CrisisAlerts = ({ alerts, onAccept, onResolve, isLoading }) => {
  const [selectedAlert, setSelectedAlert] = useState(null)
  const [showDetails, setShowDetails] = useState(false)

  const getRiskColor = (level) => {
    switch(level) {
      case 'critical': return 'bg-red-100 text-red-800 border-red-200'
      case 'high': return 'bg-orange-100 text-orange-800 border-orange-200'
      case 'medium': return 'bg-yellow-100 text-yellow-800 border-yellow-200'
      case 'low': return 'bg-green-100 text-green-800 border-green-200'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  const getRiskIcon = (level) => {
    switch(level) {
      case 'critical': return <AlertTriangle className="h-5 w-5 text-red-600" />
      case 'high': return <AlertTriangle className="h-5 w-5 text-orange-600" />
      case 'medium': return <AlertCircle className="h-5 w-5 text-yellow-600" />
      default: return <AlertCircle className="h-5 w-5 text-green-600" />
    }
  }

  const pendingAlerts = alerts?.filter(a => !a.resolved && a.escalated) || []
  const resolvedAlerts = alerts?.filter(a => a.resolved) || []

  if (isLoading) {
    return (
      <div className="animate-pulse space-y-3">
        <div className="h-24 bg-gray-200 rounded-lg"></div>
        <div className="h-24 bg-gray-200 rounded-lg"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Pending Alerts */}
      <div>
        <h3 className="text-lg font-semibold text-gray-900 mb-3 flex items-center">
          <AlertTriangle className="h-5 w-5 mr-2 text-red-500" />
          Active Alerts ({pendingAlerts.length})
        </h3>
        {pendingAlerts.length === 0 ? (
          <div className="bg-gray-50 rounded-xl p-8 text-center">
            <CheckCircle className="h-12 w-12 text-green-500 mx-auto mb-3" />
            <p className="text-gray-500">No active crisis alerts</p>
          </div>
        ) : (
          <div className="space-y-3">
            {pendingAlerts.map(alert => (
              <div
                key={alert.alert_id}
                className={`border rounded-xl p-4 ${getRiskColor(alert.risk_level)}`}
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-3">
                    {getRiskIcon(alert.risk_level)}
                    <div>
                      <div className="flex items-center space-x-2">
                        <span className="font-semibold capitalize">{alert.risk_level} Risk</span>
                        <span className="text-xs opacity-75">{alert.risk_score}% score</span>
                      </div>
                      <div className="flex items-center space-x-3 mt-1 text-sm">
                        <span className="flex items-center">
                          <User className="h-3 w-3 mr-1" />
                          User #{alert.user_id}
                        </span>
                        <span className="flex items-center">
                          <Clock className="h-3 w-3 mr-1" />
                          {formatRelativeTime(alert.detected_at)}
                        </span>
                      </div>
                      {alert.trigger_keywords?.length > 0 && (
                        <div className="flex flex-wrap gap-1 mt-2">
                          {alert.trigger_keywords.map(keyword => (
                            <span key={keyword} className="px-2 py-0.5 bg-white/50 rounded-full text-xs">
                              {keyword}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                  <div className="flex space-x-2">
                    <button
                      onClick={() => {
                        setSelectedAlert(alert)
                        setShowDetails(true)
                      }}
                      className="px-3 py-1 text-sm bg-white/80 rounded-lg hover:bg-white transition-colors"
                    >
                      View Details
                    </button>
                    <button
                      onClick={() => onAccept?.(alert.alert_id)}
                      className="px-3 py-1 text-sm bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
                    >
                      Accept
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Resolved Alerts */}
      {resolvedAlerts.length > 0 && (
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-3 flex items-center">
            <CheckCircle className="h-5 w-5 mr-2 text-green-500" />
            Resolved Alerts
          </h3>
          <div className="space-y-2">
            {resolvedAlerts.slice(0, 5).map(alert => (
              <div key={alert.alert_id} className="bg-gray-50 rounded-lg p-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <CheckCircle className="h-4 w-4 text-green-500" />
                    <div>
                      <p className="text-sm font-medium text-gray-900 capitalize">{alert.risk_level} Risk</p>
                      <p className="text-xs text-gray-500">{formatRelativeTime(alert.resolved_at)}</p>
                    </div>
                  </div>
                  <span className="text-xs text-gray-500">Resolved by volunteer</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Alert Details Modal */}
      <Modal isOpen={showDetails} onClose={() => setShowDetails(false)} title="Crisis Alert Details">
        {selectedAlert && (
          <div className="space-y-4">
            <div className={`p-4 rounded-lg ${getRiskColor(selectedAlert.risk_level)}`}>
              <div className="flex items-center space-x-2">
                {getRiskIcon(selectedAlert.risk_level)}
                <span className="font-semibold capitalize">{selectedAlert.risk_level} Risk Alert</span>
              </div>
              <p className="text-sm mt-2">Risk Score: {selectedAlert.risk_score}%</p>
            </div>

            <div>
              <h4 className="font-medium text-gray-900 mb-2">Trigger Information</h4>
              <div className="bg-gray-50 rounded-lg p-3">
                <p className="text-sm text-gray-600">Detection Method: {selectedAlert.detection_method}</p>
                {selectedAlert.trigger_keywords?.length > 0 && (
                  <div className="mt-2">
                    <p className="text-sm text-gray-600">Keywords Detected:</p>
                    <div className="flex flex-wrap gap-1 mt-1">
                      {selectedAlert.trigger_keywords.map(keyword => (
                        <span key={keyword} className="px-2 py-0.5 bg-white rounded-full text-xs">
                          {keyword}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>

            <div>
              <h4 className="font-medium text-gray-900 mb-2">User Context</h4>
              <div className="bg-gray-50 rounded-lg p-3 space-y-2">
                <div className="flex items-center text-sm">
                  <User className="h-4 w-4 mr-2 text-gray-400" />
                  <span>User ID: {selectedAlert.user_id}</span>
                </div>
                {selectedAlert.context?.recent_mood && (
                  <div className="flex items-center text-sm">
                    <AlertCircle className="h-4 w-4 mr-2 text-gray-400" />
                    <span>Recent Mood: {selectedAlert.context.recent_mood}/10</span>
                  </div>
                )}
                {selectedAlert.context?.previous_alerts && (
                  <div className="flex items-center text-sm">
                    <Clock className="h-4 w-4 mr-2 text-gray-400" />
                    <span>Previous Alerts: {selectedAlert.context.previous_alerts}</span>
                  </div>
                )}
              </div>
            </div>

            <div className="flex justify-end space-x-3 pt-4">
              <Button variant="outline" onClick={() => setShowDetails(false)}>
                Close
              </Button>
              <Button onClick={() => {
                onAccept?.(selectedAlert.alert_id)
                setShowDetails(false)
              }}>
                Accept Alert
              </Button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  )
}

export default CrisisAlerts