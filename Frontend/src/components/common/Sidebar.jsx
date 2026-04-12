import React from 'react'
import { NavLink } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import { NAV_ITEMS } from '../../routes'
import {
  Home, MessageCircle, Smile, BookOpen, Calendar, Users,
  GraduationCap, Heart, DollarSign, CalendarCheck, User, Settings,
  LayoutDashboard, AlertTriangle, FileText, Activity
} from 'lucide-react'

const iconMap = {
  Home: Home,
  MessageCircle: MessageCircle,
  Smile: Smile,
  BookOpen: BookOpen,
  Calendar: Calendar,
  Users: Users,
  GraduationCap: GraduationCap,
  Heart: Heart,
  DollarSign: DollarSign,
  CalendarCheck: CalendarCheck,
  User: User,
  Settings: Settings,
  LayoutDashboard: LayoutDashboard,
  AlertTriangle: AlertTriangle,
  FileText: FileText,
  Activity: Activity,
}

const Sidebar = ({ isOpen }) => {
  const { isAdmin, isVolunteer } = useAuth()
  
  const getNavItems = () => {
    let items = [...NAV_ITEMS.user]
    if (isVolunteer) {
      items = [...items, ...NAV_ITEMS.volunteer]
    }
    if (isAdmin) {
      items = [...items, ...NAV_ITEMS.admin]
    }
    return items
  }

  const navItems = getNavItems()

  return (
    <aside
      className={`fixed left-0 top-16 h-[calc(100vh-4rem)] bg-white dark:bg-gray-800 shadow-lg transition-all duration-300 z-20
        ${isOpen ? 'w-64' : 'w-20'}`}
    >
      <nav className="p-4 space-y-1">
        {navItems.map((item) => {
          const Icon = iconMap[item.icon]
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center space-x-3 px-3 py-2 rounded-lg transition-colors
                ${isActive
                  ? 'bg-primary-50 dark:bg-primary-900/50 text-primary-600 dark:text-primary-400'
                  : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700'
                }`
              }
            >
              <Icon className="h-5 w-5 flex-shrink-0" />
              {isOpen && <span className="text-sm font-medium">{item.name}</span>}
            </NavLink>
          )
        })}
      </nav>
    </aside>
  )
}

export default Sidebar