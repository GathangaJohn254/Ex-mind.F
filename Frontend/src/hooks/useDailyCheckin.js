import { useQuery, useMutation, useQueryClient } from 'react-query'
import { dailyCheckinService } from '../services/daily-checkin'
import { toast } from 'react-hot-toast'

export const useDailyCheckin = () => {
  const queryClient = useQueryClient()

  const { data: todayCheckin, isLoading: todayLoading } = useQuery(
    'todayCheckin',
    () => dailyCheckinService.getCheckin(),
    { staleTime: 5 * 60 * 1000 }
  )

  const { data: history, isLoading: historyLoading } = useQuery(
    'checkinHistory',
    () => dailyCheckinService.getCheckinHistory(30),
    { staleTime: 5 * 60 * 1000 }
  )

  const { data: weeklySummary, isLoading: summaryLoading } = useQuery(
    'weeklySummary',
    () => dailyCheckinService.getWeeklySummary(),
    { staleTime: 5 * 60 * 1000 }
  )

  const createMutation = useMutation(
    (data) => dailyCheckinService.createCheckin(data),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('todayCheckin')
        queryClient.invalidateQueries('checkinHistory')
        queryClient.invalidateQueries('weeklySummary')
        toast.success('Check-in saved!')
      },
      onError: (error) => {
        toast.error(error.response?.data?.message || 'Failed to save check-in')
      },
    }
  )

  const sendReminder = useMutation(
    () => dailyCheckinService.sendReminder(),
    {
      onSuccess: () => toast.success('Reminder sent!'),
      onError: () => toast.error('Failed to send reminder'),
    }
  )

  const wellnessScore = todayCheckin?.checkin?.wellness_score || 0
  const hasCheckedInToday = !!todayCheckin?.checkin

  return {
    todayCheckin: todayCheckin?.checkin,
    hasCheckedInToday,
    wellnessScore,
    history: history?.history || [],
    statistics: history?.statistics || {},
    weeklySummary: weeklySummary?.summary || {},
    isLoading: todayLoading || historyLoading || summaryLoading,
    createCheckin: createMutation.mutate,
    isCreating: createMutation.isLoading,
    sendReminder: sendReminder.mutate,
  }
}