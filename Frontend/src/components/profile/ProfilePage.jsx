import React, { useState } from 'react'
import { useAuth } from '../../context/AuthContext'
import { useQuery } from 'react-query'
import { userService } from '../../services/user'
import { User, Mail, Phone, MapPin, Briefcase, Heart, Calendar, Edit2, Award, TrendingUp } from 'lucide-react'
import ProfileView from './ProfileView'
import ProfileEdit from './ProfileEdit'
import ActivitySummary from './ActivitySummary'
import LoadingSpinner from '../common/LoadingSpinner'

const ProfilePage = () => {
  const { user, updateUser } = useAuth()
  const [isEditing, setIsEditing] = useState(false)

  const { data: profile, isLoading, refetch } = useQuery(
    'userProfile',
    () => userService.getProfile(),
    { enabled: !!user }
  )

  const { data: stats, isLoading: statsLoading } = useQuery(
    'userStats',
    () => userService.getStats(),
    { enabled: !!user }
  )

  if (isLoading || statsLoading) {
    return (
      <div className="flex justify-center py-12">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  const handleUpdateSuccess = () => {
    refetch()
    updateUser(profile)
    setIsEditing(false)
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Profile</h1>
          <p className="text-gray-600 mt-1">Manage your personal information</p>
        </div>
        {!isEditing && (
          <button
            onClick={() => setIsEditing(true)}
            className="flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
          >
            <Edit2 className="h-4 w-4 mr-2" />
            Edit Profile
          </button>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Profile Card */}
        <div className="lg:col-span-1">
          {isEditing ? (
            <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Edit Profile</h2>
              <ProfileEdit
                profile={profile}
                onSuccess={handleUpdateSuccess}
                onCancel={() => setIsEditing(false)}
              />
            </div>
          ) : (
            <ProfileView profile={profile} />
          )}
        </div>

        {/* Activity Summary */}
        <div className="lg:col-span-2">
          <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
            <ActivitySummary stats={stats} />
          </div>
        </div>
      </div>
    </div>
  )
}

export default ProfilePage