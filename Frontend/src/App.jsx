import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { Helmet } from 'react-helmet-async'
import { useAuth } from './hooks/useAuth'
import Layout from './components/common/Layout'

// Pages
import HomePage from './pages/HomePage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import AIChatPage from './pages/AIChatPage'
import MoodPage from './pages/MoodPage'
import JournalPage from './pages/JournalPage'
import DonationsPage from './pages/DonationsPage'
import BookingsPage from './pages/BookingsPage'
import ProfilePage from './pages/ProfilePage'
import SettingsPage from './pages/SettingsPage'
import PreferencesPage from './pages/PreferencesPage'
import CircleSupportPage from './pages/CircleSupportPage'
import LearnGrowPage from './pages/LearnGrowPage'
import DailyCheckinPage from './pages/DailyCheckinPage'
import TherapeuticPage from './pages/TherapeuticPage'
import VolunteerPage from './pages/VolunteerPage'
import AdminDashboardPage from './pages/AdminDashboardPage'
import ReportsPage from './pages/ReportsPage'
import PaymentSuccessPage from './pages/PaymentSuccessPage'

// Components
import ProtectedRoute from './components/common/ProtectedRoute'
import AdminRoute from './components/common/AdminRoute'
import VolunteerRoute from './components/common/VolunteerRoute'

function App() {
  return (
    <>
      <Helmet defaultTitle="Ex-Mind" titleTemplate="%s | Ex-Mind" />
      <Routes>
        {/* Public Routes */}
        <Route path="/" element={<HomePage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/payment-success" element={<PaymentSuccessPage />} />

        {/* Protected Routes */}
        <Route element={<ProtectedRoute />}>
          <Route element={<Layout />}>
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/chat" element={<AIChatPage />} />
            <Route path="/mood" element={<MoodPage />} />
            <Route path="/journal" element={<JournalPage />} />
            <Route path="/donations" element={<DonationsPage />} />
            <Route path="/bookings" element={<BookingsPage />} />
            <Route path="/profile" element={<ProfilePage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="/preferences" element={<PreferencesPage />} />
            <Route path="/circle-support" element={<CircleSupportPage />} />
            <Route path="/learn-grow" element={<LearnGrowPage />} />
            <Route path="/daily-checkin" element={<DailyCheckinPage />} />
            <Route path="/therapeutic" element={<TherapeuticPage />} />
          </Route>
        </Route>

        {/* Volunteer Routes */}
        <Route element={<VolunteerRoute />}>
          <Route element={<Layout />}>
            <Route path="/volunteer" element={<VolunteerPage />} />
          </Route>
        </Route>

        {/* Admin Routes */}
        <Route element={<AdminRoute />}>
          <Route element={<Layout />}>
            <Route path="/admin" element={<AdminDashboardPage />} />
            <Route path="/admin/reports" element={<ReportsPage />} />
          </Route>
        </Route>

        {/* 404 - Not Found */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </>
  )
}

export default App