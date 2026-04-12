import React from 'react'
import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'

const VolunteerRoute = () => {
  const { isAuthenticated, isVolunteer, isAdmin, loading } = useAuth()

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  return isAuthenticated && (isVolunteer || isAdmin) ? <Outlet /> : <Navigate to="/dashboard" replace />
}

export default VolunteerRoute