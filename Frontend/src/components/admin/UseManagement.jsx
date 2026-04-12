import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { adminService } from '../../services/admin'
import { Search, Edit2, Ban, UserCheck, UserX, Trash2, Mail, Phone } from 'lucide-react'
import Modal from '../common/Modal'
import Button from '../common/Button'
import { toast } from 'react-hot-toast'

const UserManagement = () => {
  const [search, setSearch] = useState('')
  const [selectedUser, setSelectedUser] = useState(null)
  const [showModal, setShowModal] = useState(false)
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery(
    ['adminUsers', search],
    () => adminService.searchUsers(search),
    { enabled: search.length > 2 }
  )

  const manageUserMutation = useMutation(
    ({ userId, action }) => adminService.manageUser(userId, action),
    {
      onSuccess: () => {
        queryClient.invalidateQueries(['adminUsers'])
        toast.success('User updated successfully')
        setShowModal(false)
      },
      onError: () => toast.error('Failed to update user'),
    }
  )

  const handleAction = (action) => {
    manageUserMutation.mutate({ userId: selectedUser?.user_id, action })
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-900">User Management</h2>
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search by email or name..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 w-64"
          />
        </div>
      </div>

      <div className="bg-white rounded-xl overflow-hidden border border-gray-100">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">User</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Contact</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Joined</th>
              <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {data?.users?.map((user) => (
              <tr key={user.user_id} className="hover:bg-gray-50">
                <td className="px-6 py-4">
                  <div className="flex items-center">
                    <div className="h-10 w-10 rounded-full bg-primary-100 flex items-center justify-center">
                      <span className="text-primary-600 font-medium">
                        {user.first_name?.[0]}{user.last_name?.[0]}
                      </span>
                    </div>
                    <div className="ml-4">
                      <div className="text-sm font-medium text-gray-900">
                        {user.first_name} {user.last_name}
                      </div>
                      <div className="text-sm text-gray-500">{user.email}</div>
                    </div>
                  </div>
                </td>
                <td className="px-6 py-4">
                  <div className="flex items-center space-x-2 text-sm text-gray-500">
                    <Mail className="h-4 w-4" />
                    <span>{user.email}</span>
                  </div>
                  {user.phone && (
                    <div className="flex items-center space-x-2 text-sm text-gray-500 mt-1">
                      <Phone className="h-4 w-4" />
                      <span>{user.phone}</span>
                    </div>
                  )}
                </td>
                <td className="px-6 py-4">
                  <span className={`px-2 py-1 text-xs rounded-full ${
                    user.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                  }`}>
                    {user.is_active ? 'Active' : 'Inactive'}
                  </span>
                  {user.is_admin && (
                    <span className="ml-2 px-2 py-1 text-xs rounded-full bg-purple-100 text-purple-800">
                      Admin
                    </span>
                  )}
                  {user.is_volunteer && (
                    <span className="ml-2 px-2 py-1 text-xs rounded-full bg-blue-100 text-blue-800">
                      Volunteer
                    </span>
                  )}
                </td>
                <td className="px-6 py-4 text-sm text-gray-500">
                  {new Date(user.created_at).toLocaleDateString()}
                </td>
                <td className="px-6 py-4 text-right">
                  <button
                    onClick={() => {
                      setSelectedUser(user)
                      setShowModal(true)
                    }}
                    className="text-gray-400 hover:text-gray-600 mr-3"
                  >
                    <Edit2 className="h-4 w-4" />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title="Manage User">
        {selectedUser && (
          <div className="space-y-4">
            <div className="bg-gray-50 rounded-lg p-4">
              <p className="font-medium text-gray-900">{selectedUser.first_name} {selectedUser.last_name}</p>
              <p className="text-sm text-gray-500">{selectedUser.email}</p>
            </div>
            <div className="space-y-2">
              <Button onClick={() => handleAction(selectedUser.is_active ? 'deactivate' : 'activate')} variant="outline" className="w-full">
                {selectedUser.is_active ? <Ban className="h-4 w-4 mr-2" /> : <UserCheck className="h-4 w-4 mr-2" />}
                {selectedUser.is_active ? 'Deactivate User' : 'Activate User'}
              </Button>
              {!selectedUser.is_admin && (
                <Button onClick={() => handleAction('make_admin')} variant="outline" className="w-full">
                  Make Admin
                </Button>
              )}
              {selectedUser.is_admin && !selectedUser.is_volunteer && (
                <Button onClick={() => handleAction('remove_admin')} variant="outline" className="w-full">
                  Remove Admin
                </Button>
              )}
              {!selectedUser.is_volunteer && (
                <Button onClick={() => handleAction('make_volunteer')} variant="outline" className="w-full">
                  Make Volunteer
                </Button>
              )}
              {selectedUser.is_volunteer && (
                <Button onClick={() => handleAction('remove_volunteer')} variant="outline" className="w-full">
                  Remove Volunteer
                </Button>
              )}
              <Button onClick={() => handleAction('ban')} variant="danger" className="w-full">
                <UserX className="h-4 w-4 mr-2" />
                Ban User
              </Button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  )
}

export default UserManagement