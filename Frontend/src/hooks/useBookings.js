import { useQuery, useMutation, useQueryClient } from 'react-query'
import { bookingService } from '../services/bookings'
import { toast } from 'react-hot-toast'

export const useBookings = () => {
  const queryClient = useQueryClient()

  const { data: userBookings, isLoading: userLoading } = useQuery(
    'userBookings',
    () => bookingService.getUserBookings(),
    { staleTime: 5 * 60 * 1000 }
  )

  const { data: upcomingBookings } = useQuery(
    'upcomingBookings',
    () => bookingService.getUserBookings('confirmed'),
    { staleTime: 5 * 60 * 1000 }
  )

  const createMutation = useMutation(
    (data) => bookingService.createBooking(data),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('userBookings')
        queryClient.invalidateQueries('upcomingBookings')
        toast.success('Booking request sent!')
      },
      onError: (error) => {
        toast.error(error.response?.data?.message || 'Failed to create booking')
      },
    }
  )

  const cancelMutation = useMutation(
    (id) => bookingService.cancelBooking(id),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('userBookings')
        queryClient.invalidateQueries('upcomingBookings')
        toast.success('Booking cancelled')
      },
      onError: () => toast.error('Failed to cancel booking'),
    }
  )

  const rescheduleMutation = useMutation(
    ({ id, newStart, duration }) => bookingService.rescheduleBooking(id, newStart, duration),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('userBookings')
        queryClient.invalidateQueries('upcomingBookings')
        toast.success('Booking rescheduled')
      },
      onError: () => toast.error('Failed to reschedule booking'),
    }
  )

  const getAvailableSlots = async (volunteerId, date, duration = 30) => {
    try {
      return await bookingService.getAvailableSlots(volunteerId, date, duration)
    } catch (error) {
      toast.error('Failed to load available slots')
      return []
    }
  }

  const addFeedback = async (bookingId, rating, feedback) => {
    try {
      await bookingService.addFeedback(bookingId, rating, feedback)
      toast.success('Thank you for your feedback!')
      queryClient.invalidateQueries('userBookings')
    } catch (error) {
      toast.error('Failed to submit feedback')
    }
  }

  return {
    userBookings: userBookings?.bookings || [],
    upcomingBookings: upcomingBookings?.bookings || [],
    isLoading: userLoading,
    createBooking: createMutation.mutate,
    isCreating: createMutation.isLoading,
    cancelBooking: cancelMutation.mutate,
    isCancelling: cancelMutation.isLoading,
    rescheduleBooking: rescheduleMutation.mutate,
    isRescheduling: rescheduleMutation.isLoading,
    getAvailableSlots,
    addFeedback,
  }
}