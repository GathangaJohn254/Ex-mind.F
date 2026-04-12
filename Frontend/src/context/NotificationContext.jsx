import React, { createContext, useState, useContext, useEffect } from 'react'
import toast from 'react-hot-toast'
import { notificationService } from '../services/notifications'
import { useAuth } from "../context/AuthContext";

const NotificationContext = createContext()

export const useNotifications = () => {
  const context = useContext(NotificationContext)
  if (!context) {
    throw new Error('useNotifications must be used within NotificationProvider')
  }
  return context
}

export const NotificationProvider = ({ children }) => {
  const [notifications, setNotifications] = useState([])
  const [unreadCount, setUnreadCount] = useState(0)
  const [loading, setLoading] = useState(false)
  const { isAuthenticated } = useAuth()

  const fetchNotifications = async () => {
    if (!isAuthenticated) return
    
    setLoading(true)
    try {
      const data = await notificationService.getNotifications()
      setNotifications(data.notifications)
      setUnreadCount(data.unread_count)
    } catch (error) {
      console.error('Failed to fetch notifications:', error)
    } finally {
      setLoading(false)
    }
  }

  const markAsRead = async (notificationIds) => {
    try {
      await notificationService.markAsRead(notificationIds)
      setNotifications(prev =>
        prev.map(n =>
          notificationIds.includes(n.notification_id)
            ? { ...n, read: true }
            : n
        )
      )
      setUnreadCount(prev => prev - notificationIds.length)
    } catch (error) {
      console.error('Failed to mark as read:', error)
    }
  }

  const markAllAsRead = async () => {
    try {
      await notificationService.markAllAsRead()
      setNotifications(prev =>
        prev.map(n => ({ ...n, read: true }))
      )
      setUnreadCount(0)
    } catch (error) {
      console.error('Failed to mark all as read:', error)
    }
  }

  const deleteNotification = async (notificationId) => {
    try {
      await notificationService.deleteNotification(notificationId)
      setNotifications(prev =>
        prev.filter(n => n.notification_id !== notificationId)
      )
      if (!notifications.find(n => n.notification_id === notificationId)?.read) {
        setUnreadCount(prev => prev - 1)
      }
    } catch (error) {
      console.error('Failed to delete notification:', error)
    }
  }

  const showToast = (notification) => {
    const toastOptions = {
      duration: 5000,
      icon: notification.type === 'crisis_alert' ? '🚨' : '🔔',
    }
    
    if (notification.type === 'crisis_alert') {
      toast.error(notification.title, toastOptions)
    } else if (notification.type === 'booking_reminder') {
      toast.success(notification.title, toastOptions)
    } else {
      toast(notification.title, toastOptions)
    }
  }

  useEffect(() => {
    if (isAuthenticated) {
      fetchNotifications()
      
      // Poll for new notifications every 30 seconds
      const interval = setInterval(fetchNotifications, 30000)
      return () => clearInterval(interval)
    }
  }, [isAuthenticated])

  const value = {
    notifications,
    unreadCount,
    loading,
    fetchNotifications,
    markAsRead,
    markAllAsRead,
    deleteNotification,
    showToast,
  }

  return (
    <NotificationContext.Provider value={value}>
      {children}
    </NotificationContext.Provider>
  )
}