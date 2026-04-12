export const APP_NAME = 'Ex-Mind'
export const APP_DESCRIPTION = 'AI-Powered Mental Wellness Platform'

export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000/api/v1'
export const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:5000'

export const LANGUAGES = [
  { code: 'en', name: 'English', nativeName: 'English' },
  { code: 'sw', name: 'Swahili', nativeName: 'Kiswahili' },
]

export const THEMES = [
  { id: 'light', name: 'Light', icon: 'Sun' },
  { id: 'dark', name: 'Dark', icon: 'Moon' },
  { id: 'system', name: 'System', icon: 'Monitor' },
]

export const MOOD_EMOJIS = {
  1: '😢',
  2: '😞',
  3: '😕',
  4: '😐',
  5: '🙂',
  6: '😊',
  7: '😄',
  8: '😃',
  9: '🥰',
  10: '🤩',
}

export const MOOD_LABELS = {
  1: 'Very Bad',
  2: 'Bad',
  3: 'Poor',
  4: 'Fair',
  5: 'Okay',
  6: 'Good',
  7: 'Very Good',
  8: 'Great',
  9: 'Excellent',
  10: 'Amazing',
}

export const EMOTIONS = [
  'happy', 'sad', 'anxious', 'angry', 'calm', 
  'excited', 'tired', 'stressed', 'hopeful', 'grateful', 
  'lonely', 'peaceful', 'overwhelmed', 'motivated'
]

export const ACTIVITIES = [
  'exercised', 'meditated', 'socialized', 'worked', 'studied',
  'walked', 'read', 'cooked', 'gardened', 'listened_music',
  'watched_movie', 'talked_to_friend', 'journaled', 'slept_well'
]

export const SESSION_TYPES = [
  { value: 'initial', label: 'Initial Consultation' },
  { value: 'followup', label: 'Follow-up Session' },
  { value: 'crisis', label: 'Crisis Support' },
  { value: 'therapy', label: 'Therapy Session' },
  { value: 'consultation', label: 'General Consultation' },
]

export const SESSION_MODES = [
  { value: 'voice', label: 'Voice Call', icon: 'Phone' },
  { value: 'video', label: 'Video Call', icon: 'Video' },
  { value: 'chat', label: 'Text Chat', icon: 'MessageCircle' },
  { value: 'in_person', label: 'In Person', icon: 'MapPin' },
]

export const DONATION_AMOUNTS = [100, 250, 500, 1000, 2500, 5000, 10000]
export const DONATION_PURPOSES = [
  { value: 'general', label: 'General Support' },
  { value: 'crisis_support', label: 'Crisis Support Services' },
  { value: 'operations', label: 'Operational Costs' },
  { value: 'development', label: 'Platform Development' },
]

export const NOTIFICATION_TYPES = {
  CRISIS_ALERT: 'crisis_alert',
  BOOKING_REMINDER: 'booking_reminder',
  BOOKING_CONFIRMATION: 'booking_confirmation',
  DONATION_RECEIPT: 'donation_receipt',
  CIRCLE_INVITE: 'circle_invite',
  DAILY_REMINDER: 'daily_reminder',
  SYSTEM_UPDATE: 'system_update',
}

export const CRISIS_LEVELS = {
  low: { label: 'Low Risk', color: 'bg-green-500', textColor: 'text-green-700' },
  medium: { label: 'Medium Risk', color: 'bg-yellow-500', textColor: 'text-yellow-700' },
  high: { label: 'High Risk', color: 'bg-orange-500', textColor: 'text-orange-700' },
  critical: { label: 'Critical Risk', color: 'bg-red-500', textColor: 'text-red-700' },
}

export const STORAGE_KEYS = {
  TOKEN: 'exmind_token',
  REFRESH_TOKEN: 'exmind_refresh_token',
  USER: 'exmind_user',
  THEME: 'exmind_theme',
  LANGUAGE: 'exmind_language',
}