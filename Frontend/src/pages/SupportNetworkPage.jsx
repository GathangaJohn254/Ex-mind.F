import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { circleSupportService } from '../services/circle-support'
import { Users, UserPlus, Shield, Heart, Mail, Phone, MoreVertical, Edit, Trash2, Activity, AlertCircle, CheckCircle } from 'lucide-react'
import AddMember from '../components/support-network/AddMember'
import PermissionSettings from '../components/support-network/PermissionSettings'
import Modal from '../components/common/Modal'
import Button from '../components/common/Button'
import LoadingSpinner from '../components/common/LoadingSpinner'
import { formatRelativeTime } from '../utils/helpers'
import { toast } from 'react-hot-toast'

const SupportNetworkPage = () => {
  const [showAddModal, setShowAddModal] = useState(false)
  const [selectedMember, setSelectedMember] = useState(null)
  const [showPermissionsModal, setShowPermissionsModal] = useState(false)
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery('circleSupport', () => circleSupportService.getCircle())

  const removeMemberMutation = useMutation(
    (memberId) => circleSupportService.removeMember(memberId),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('circleSupport')
        toast.success('Member removed')
      },
      onError: () => toast.error('Failed to remove member'),
    }
  )

  const updatePermissionsMutation = useMutation(
    ({ memberId, permissions }) => circleSupportService.updatePermissions(memberId, permissions),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('circleSupport')
        toast.success('Permissions updated')
        setShowPermissionsModal(false)
      },
      onError: () => toast.error('Failed to update permissions'),
    }
  )

  const myCircle = data?.my_circle || []
  const memberOf = data?.member_of || []

  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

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

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Support Network</h1>
          <p className="text-gray-600 mt-1">Invite trusted people to support your wellness journey</p>
        </div>
        <Button onClick={() => setShowAddModal(true)}>
          <UserPlus className="h-4 w-4 mr-2" />
          Invite Member
        </Button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">My Supporters</p>
              <p className="text-2xl font-bold text-gray-900">{myCircle.length}</p>
            </div>
            <Users className="h-8 w-8 text-primary-600" />
          </div>
        </div>
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Supporting Others</p>
              <p className="text-2xl font-bold text-gray-900">{memberOf.length}</p>
            </div>
            <Heart className="h-8 w-8 text-green-600" />
          </div>
        </div>
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Emergency Contacts</p>
              <p className="text-2xl font-bold text-gray-900">{myCircle.filter(m => m.is_emergency_contact).length}</p>
            </div>
            <AlertCircle className="h-8 w-8 text-red-500" />
          </div>
        </div>
      </div>

      {/* My Supporters Section */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <Users className="h-5 w-5 mr-2 text-gray-500" />
          My Supporters
        </h2>
        {myCircle.length === 0 ? (
          <div className="text-center py-12">
            <Users className="h-12 w-12 text-gray-300 mx-auto mb-3" />
            <p className="text-gray-500">Your support network is empty</p>
            <button
              onClick={() => setShowAddModal(true)}
              className="mt-2 text-primary-600 hover:text-primary-700"
            >
              Invite someone to support you
            </button>
          </div>
        ) : (
          <div className="space-y-3">
            {myCircle.map(member => (
              <div key={member.member_id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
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
                          Emergency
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
                      <p className="text-xs text-gray-400 mt-1">Nickname: {member.nickname}</p>
                    )}
                    <p className="text-xs text-gray-400 mt-1">
                      Joined {formatRelativeTime(member.created_at)}
                    </p>
                  </div>
                </div>
                <div className="flex space-x-1">
                  <button
                    onClick={() => {
                      setSelectedMember(member)
                      setShowPermissionsModal(true)
                    }}
                    className="p-2 text-gray-400 hover:text-primary-600 rounded-lg hover:bg-gray-100"
                    title="Edit Permissions"
                  >
                    <Shield className="h-4 w-4" />
                  </button>
                  <button
                    onClick={() => {
                      if (confirm(`Remove ${member.name} from your support network?`)) {
                        removeMemberMutation.mutate(member.member_id)
                      }
                    }}
                    className="p-2 text-gray-400 hover:text-red-600 rounded-lg hover:bg-gray-100"
                    title="Remove Member"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* People I'm Supporting Section */}
      {memberOf.length > 0 && (
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <Heart className="h-5 w-5 mr-2 text-gray-500" />
            People I'm Supporting
          </h2>
          <div className="space-y-3">
            {memberOf.map(member => (
              <div key={member.circle_id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                <div className="flex items-center space-x-3">
                  <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center">
                    <span className="text-primary-600 font-medium">{getInitials(member.name)}</span>
                  </div>
                  <div>
                    <div className="flex items-center space-x-2">
                      <h4 className="font-medium text-gray-900">{member.name}</h4>
                      <span className={`px-2 py-0.5 text-xs rounded-full ${getRelationshipBadge(member.relationship)}`}>
                        {member.relationship}
                      </span>
                    </div>
                    <p className="text-xs text-gray-400 mt-1">
                      Added {formatRelativeTime(member.created_at)}
                    </p>
                  </div>
                </div>
                <div className="text-sm text-gray-500">
                  {member.permissions?.receive_crisis_alerts && (
                    <span className="text-xs text-orange-600">Receives crisis alerts</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Safety Tips */}
      <div className="bg-blue-50 rounded-xl p-4">
        <h3 className="font-semibold text-blue-800 mb-2">🛡️ Safety Tips</h3>
        <ul className="space-y-1 text-sm text-blue-700">
          <li>• Only invite people you trust with your personal information</li>
          <li>• Review permissions carefully - you can always change them later</li>
          <li>• Emergency contacts will be notified in crisis situations</li>
          <li>• You can remove members at any time</li>
        </ul>
      </div>

      {/* Modals */}
      <Modal isOpen={showAddModal} onClose={() => setShowAddModal(false)} title="Invite to Your Support Network">
        <AddMember
          onSuccess={() => {
            setShowAddModal(false)
            queryClient.invalidateQueries('circleSupport')
          }}
          onCancel={() => setShowAddModal(false)}
        />
      </Modal>

      <Modal isOpen={showPermissionsModal} onClose={() => setShowPermissionsModal(false)} title="Edit Permissions">
        {selectedMember && (
          <PermissionSettings
            member={selectedMember}
            onSave={(permissions) => {
              updatePermissionsMutation.mutate({ memberId: selectedMember.member_id, permissions })
            }}
            onCancel={() => setShowPermissionsModal(false)}
          />
        )}
      </Modal>
    </div>
  )
}

export default SupportNetworkPage