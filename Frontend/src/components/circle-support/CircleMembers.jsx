import React, { useState } from 'react'
import { User, Shield, MoreVertical, Edit, Trash2, Mail, Phone } from 'lucide-react'
import { formatRelativeTime } from '../../utils/helpers'
import Modal from '../common/Modal'
import PermissionSettings from './PermissionSettings'

const CircleMembers = ({ members, onRemove, onUpdatePermissions, isOwner = true }) => {
  const [selectedMember, setSelectedMember] = useState(null)
  const [showPermissionsModal, setShowPermissionsModal] = useState(false)

  const getInitials = (name) => {
    return name?.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2) || 'U'
  }

  const getRelationshipBadge = (relationship) => {
    const badges = {
      family: 'bg-purple-100 text-purple-800',
      friend: 'bg-blue-100 text-blue-800',
      partner: 'bg-pink-100 text-pink-800',
      parent: 'bg-green-100 text-green-800',
      sibling: 'bg-indigo-100 text-indigo-800',
      therapist: 'bg-teal-100 text-teal-800',
      doctor: 'bg-cyan-100 text-cyan-800',
    }
    return badges[relationship] || 'bg-gray-100 text-gray-800'
  }

  const handleEditPermissions = (member) => {
    setSelectedMember(member)
    setShowPermissionsModal(true)
  }

  const handleRemove = (member) => {
    if (confirm(`Remove ${member.name} from your support circle?`)) {
      onRemove?.(member.member_id)
    }
  }

  return (
    <>
      <div className="space-y-3">
        {members.map((member) => (
          <div key={member.member_id} className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 hover:shadow-md transition-shadow">
            <div className="flex items-start justify-between">
              <div className="flex items-center space-x-3">
                <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center">
                  {member.photo_url ? (
                    <img src={member.photo_url} alt={member.name} className="w-10 h-10 rounded-full object-cover" />
                  ) : (
                    <span className="text-primary-600 font-medium">{getInitials(member.name)}</span>
                  )}
                </div>
                <div>
                  <div className="flex items-center space-x-2">
                    <h4 className="font-medium text-gray-900">{member.name}</h4>
                    <span className={`px-2 py-0.5 text-xs rounded-full ${getRelationshipBadge(member.relationship)}`}>
                      {member.relationship}
                    </span>
                    {member.is_emergency_contact && (
                      <span className="px-2 py-0.5 text-xs rounded-full bg-red-100 text-red-800">
                        Emergency Contact
                      </span>
                    )}
                  </div>
                  <div className="flex items-center space-x-3 mt-1 text-xs text-gray-500">
                    <span className="flex items-center">
                      <Mail className="h-3 w-3 mr-1" />
                      {member.email}
                    </span>
                    {member.phone && (
                      <span className="flex items-center">
                        <Phone className="h-3 w-3 mr-1" />
                        {member.phone}
                      </span>
                    )}
                  </div>
                  {member.nickname && (
                    <p className="text-xs text-gray-500 mt-1">Nickname: {member.nickname}</p>
                  )}
                  <p className="text-xs text-gray-400 mt-1">
                    Joined {formatRelativeTime(member.created_at)}
                  </p>
                </div>
              </div>
              {isOwner && (
                <div className="flex space-x-1">
                  <button
                    onClick={() => handleEditPermissions(member)}
                    className="p-2 text-gray-400 hover:text-primary-600 rounded-lg hover:bg-gray-100"
                    title="Edit Permissions"
                  >
                    <Shield className="h-4 w-4" />
                  </button>
                  <button
                    onClick={() => handleRemove(member)}
                    className="p-2 text-gray-400 hover:text-red-600 rounded-lg hover:bg-gray-100"
                    title="Remove Member"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      <Modal
        isOpen={showPermissionsModal}
        onClose={() => setShowPermissionsModal(false)}
        title={`Permissions for ${selectedMember?.name}`}
      >
        {selectedMember && (
          <PermissionSettings
            member={selectedMember}
            onSave={(permissions) => {
              onUpdatePermissions?.(selectedMember.member_id, permissions)
              setShowPermissionsModal(false)
            }}
            onCancel={() => setShowPermissionsModal(false)}
          />
        )}
      </Modal>
    </>
  )
}

export default CircleMembers