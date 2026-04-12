import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { Users, UserPlus, Bell, Shield, Activity } from 'lucide-react'
import { circleSupportService } from '../../services/circle-support'
import CircleMembers from './CircleMembers'
import AddMemberForm from './AddMemberForm'
import CircleActivity from './CircleActivity'
import PermissionSettings from './PermissionsSettings'
import Modal from '../common/Modal'
import Button from '../common/Button'

const CircleSupportPage = () => {
  const [showAddModal, setShowAddModal] = useState(false)
  const [showActivityModal, setShowActivityModal] = useState(false)
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery('circleSupport', () => circleSupportService.getCircle())

  const removeMemberMutation = useMutation(
    (memberId) => circleSupportService.removeMember(memberId),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('circleSupport')
      },
    }
  )

  const updatePermissionsMutation = useMutation(
    ({ memberId, permissions }) => circleSupportService.updatePermissions(memberId, permissions),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('circleSupport')
      },
    }
  )

  const myCircle = data?.my_circle || []
  const memberOf = data?.member_of || []

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Circle of Support</h1>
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
              <p className="text-sm text-gray-500">My Circle</p>
              <p className="text-2xl font-bold text-gray-900">{myCircle.length}</p>
            </div>
            <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center">
              <Users className="h-5 w-5 text-primary-600" />
            </div>
          </div>
        </div>
        <div className="bg-white rounded-xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Supporting Me</p>
              <p className="text-2xl font-bold text-gray-900">{memberOf.length}</p>
            </div>
            <div className="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center">
              <Heart className="h-5 w-5 text-green-600" />
            </div>
          </div>
        </div>
        <div 
          className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 cursor-pointer hover:shadow-md transition-shadow"
          onClick={() => setShowActivityModal(true)}
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Recent Activity</p>
              <p className="text-2xl font-bold text-gray-900">View</p>
            </div>
            <div className="w-10 h-10 bg-orange-100 rounded-full flex items-center justify-center">
              <Activity className="h-5 w-5 text-orange-600" />
            </div>
          </div>
        </div>
      </div>

      {/* My Circle Section */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <Users className="h-5 w-5 mr-2 text-gray-500" />
          My Support Circle
        </h2>
        {myCircle.length === 0 ? (
          <div className="text-center py-12">
            <Users className="h-12 w-12 text-gray-300 mx-auto mb-3" />
            <p className="text-gray-500">Your support circle is empty</p>
            <button
              onClick={() => setShowAddModal(true)}
              className="mt-2 text-primary-600 hover:text-primary-700"
            >
              Invite someone to support you
            </button>
          </div>
        ) : (
          <CircleMembers
            members={myCircle}
            onRemove={(memberId) => removeMemberMutation.mutate(memberId)}
            onUpdatePermissions={(memberId, permissions) => updatePermissionsMutation.mutate({ memberId, permissions })}
          />
        )}
      </div>

      {/* Circles I'm In Section */}
      {memberOf.length > 0 && (
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <Heart className="h-5 w-5 mr-2 text-gray-500" />
            Circles Supporting Me
          </h2>
          <CircleMembers members={memberOf} isOwner={false} />
        </div>
      )}

      {/* Add Member Modal */}
      <Modal isOpen={showAddModal} onClose={() => setShowAddModal(false)} title="Invite to Your Circle">
        <AddMemberForm
          onSuccess={() => {
            setShowAddModal(false)
            queryClient.invalidateQueries('circleSupport')
          }}
          onCancel={() => setShowAddModal(false)}
        />
      </Modal>

      {/* Activity Modal */}
      <Modal isOpen={showActivityModal} onClose={() => setShowActivityModal(false)} title="Circle Activity" size="lg">
        <CircleActivity />
      </Modal>
    </div>
  )
}

export default CircleSupportPage