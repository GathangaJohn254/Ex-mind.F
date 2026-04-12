import React from 'react'
import { User, Mail, Phone, MapPin, Briefcase, Heart, Calendar, Award } from 'lucide-react'
import { formatDate } from '../../utils/helpers'

const ProfileView = ({ profile }) => {
  const getInitials = () => {
    return `${profile?.first_name?.[0] || ''}${profile?.last_name?.[0] || ''}`.toUpperCase()
  }

  const infoSections = [
    {
      title: 'Personal Information',
      icon: User,
      fields: [
        { label: 'Full Name', value: `${profile?.first_name} ${profile?.last_name}`, icon: User },
        { label: 'Email', value: profile?.email, icon: Mail },
        { label: 'Phone', value: profile?.phone || 'Not provided', icon: Phone },
        { label: 'Member Since', value: formatDate(profile?.created_at, 'MMMM yyyy'), icon: Calendar },
      ],
    },
    {
      title: 'Professional',
      icon: Briefcase,
      fields: [
        { label: 'Occupation', value: profile?.occupation || 'Not specified', icon: Briefcase },
        { label: 'Company', value: profile?.company || 'Not specified', icon: Briefcase },
        { label: 'Location', value: profile?.location || 'Not specified', icon: MapPin },
      ],
    },
    {
      title: 'Emergency Contact',
      icon: Heart,
      fields: [
        { label: 'Name', value: profile?.emergency_contact_name || 'Not set', icon: User },
        { label: 'Phone', value: profile?.emergency_contact_phone || 'Not set', icon: Phone },
        { label: 'Relationship', value: profile?.emergency_contact_relation || 'Not set', icon: Heart },
      ],
    },
  ]

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
      {/* Cover Photo */}
      <div className="h-24 bg-gradient-to-r from-primary-500 to-secondary-500" />

      {/* Avatar */}
      <div className="px-6 pb-6">
        <div className="flex flex-col items-center -mt-12 mb-4">
          <div className="w-24 h-24 rounded-full bg-white p-1 shadow-lg">
            <div className="w-full h-full rounded-full bg-primary-100 flex items-center justify-center">
              {profile?.photo_url ? (
                <img src={profile.photo_url} alt={profile.first_name} className="w-full h-full rounded-full object-cover" />
              ) : (
                <span className="text-2xl font-bold text-primary-600">{getInitials()}</span>
              )}
            </div>
          </div>
          <h2 className="mt-3 text-xl font-bold text-gray-900">{profile?.first_name} {profile?.last_name}</h2>
          {profile?.bio && (
            <p className="text-sm text-gray-600 text-center mt-1 max-w-xs">{profile.bio}</p>
          )}
        </div>

        {/* Info Sections */}
        <div className="space-y-6">
          {infoSections.map((section, idx) => (
            <div key={idx}>
              <div className="flex items-center space-x-2 mb-3">
                <section.icon className="h-5 w-5 text-primary-600" />
                <h3 className="font-semibold text-gray-900">{section.title}</h3>
              </div>
              <div className="space-y-3">
                {section.fields.map((field, fieldIdx) => (
                  <div key={fieldIdx} className="flex items-center space-x-3 text-sm">
                    <field.icon className="h-4 w-4 text-gray-400" />
                    <span className="text-gray-500 w-28">{field.label}</span>
                    <span className="text-gray-900 flex-1">{field.value}</span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>

        {/* Stats Badges */}
        <div className="mt-6 pt-6 border-t border-gray-100">
          <div className="flex justify-around">
            <div className="text-center">
              <Award className="h-5 w-5 text-yellow-500 mx-auto mb-1" />
              <p className="text-xs text-gray-500">Member</p>
            </div>
            <div className="text-center">
              <Heart className="h-5 w-5 text-red-500 mx-auto mb-1" />
              <p className="text-xs text-gray-500">Supporter</p>
            </div>
            <div className="text-center">
              <User className="h-5 w-5 text-blue-500 mx-auto mb-1" />
              <p className="text-xs text-gray-500">Verified</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ProfileView