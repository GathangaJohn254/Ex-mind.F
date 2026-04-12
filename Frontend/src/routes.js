// Route configuration
export const ROUTES = {
  // Public
  HOME: '/',
  LOGIN: '/login',
  REGISTER: '/register',
  PAYMENT_SUCCESS: '/payment-success',

  // Protected
  DASHBOARD: '/dashboard',
  CHAT: '/chat',
  MOOD: '/mood',
  JOURNAL: '/journal',
  DONATIONS: '/donations',
  BOOKINGS: '/bookings',
  PROFILE: '/profile',
  SETTINGS: '/settings',
  PREFERENCES: '/preferences',
  CIRCLE_SUPPORT: '/circle-support',
  LEARN_GROW: '/learn-grow',
  DAILY_CHECKIN: '/daily-checkin',
  THERAPEUTIC: '/therapeutic',

  // Volunteer
  VOLUNTEER: '/volunteer',

  // Admin
  ADMIN: '/admin',
  ADMIN_REPORTS: '/admin/reports',
}

export const NAV_ITEMS = {
  user: [
    { name: 'Dashboard', path: ROUTES.DASHBOARD, icon: 'Home' },
    { name: 'AI Chat', path: ROUTES.CHAT, icon: 'MessageCircle' },
    { name: 'Mood Tracker', path: ROUTES.MOOD, icon: 'Smile' },
    { name: 'Journal', path: ROUTES.JOURNAL, icon: 'BookOpen' },
    { name: 'Daily Check-in', path: ROUTES.DAILY_CHECKIN, icon: 'Calendar' },
    { name: 'Circle of Support', path: ROUTES.CIRCLE_SUPPORT, icon: 'Users' },
    { name: 'Learn & Grow', path: ROUTES.LEARN_GROW, icon: 'GraduationCap' },
    { name: 'Therapeutic Tools', path: ROUTES.THERAPEUTIC, icon: 'Heart' },
    { name: 'Donations', path: ROUTES.DONATIONS, icon: 'DollarSign' },
    { name: 'Bookings', path: ROUTES.BOOKINGS, icon: 'CalendarCheck' },
    { name: 'Profile', path: ROUTES.PROFILE, icon: 'User' },
    { name: 'Settings', path: ROUTES.SETTINGS, icon: 'Settings' },
  ],
  volunteer: [
    { name: 'Volunteer Dashboard', path: ROUTES.VOLUNTEER, icon: 'LayoutDashboard' },
    { name: 'Crisis Alerts', path: `${ROUTES.VOLUNTEER}/alerts`, icon: 'AlertTriangle' },
    { name: 'My Sessions', path: `${ROUTES.VOLUNTEER}/sessions`, icon: 'CalendarCheck' },
  ],
  admin: [
    { name: 'Admin Dashboard', path: ROUTES.ADMIN, icon: 'LayoutDashboard' },
    { name: 'User Management', path: `${ROUTES.ADMIN}/users`, icon: 'Users' },
    { name: 'Donation Reports', path: `${ROUTES.ADMIN}/donations`, icon: 'DollarSign' },
    { name: 'Crisis Reports', path: `${ROUTES.ADMIN}/crisis`, icon: 'AlertTriangle' },
    { name: 'System Health', path: `${ROUTES.ADMIN}/health`, icon: 'Activity' },
    { name: 'Reports', path: ROUTES.ADMIN_REPORTS, icon: 'FileText' },
  ],
}