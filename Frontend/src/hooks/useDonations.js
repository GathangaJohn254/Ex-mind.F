import { useQuery, useMutation, useQueryClient } from 'react-query'
import { donationService } from '../services/donations'
import { toast } from 'react-hot-toast'

export const useDonations = () => {
  const queryClient = useQueryClient()

  const { data: stats, isLoading: statsLoading } = useQuery(
    'donationStats',
    () => donationService.getStats(),
    { refetchInterval: 30000 }
  )

  const { data: history, isLoading: historyLoading } = useQuery(
    'donationHistory',
    () => donationService.getDonations(),
    { staleTime: 5 * 60 * 1000 }
  )

  const { data: leaderboard, isLoading: leaderboardLoading } = useQuery(
    'donationLeaderboard',
    () => donationService.getLeaderboard(),
    { staleTime: 5 * 60 * 1000 }
  )

  const createMutation = useMutation(
    (data) => donationService.createDonation(data),
    {
      onSuccess: () => {
        queryClient.invalidateQueries('donationStats')
        queryClient.invalidateQueries('donationHistory')
        toast.success('Donation created successfully')
      },
      onError: (error) => {
        toast.error(error.response?.data?.message || 'Failed to create donation')
      },
    }
  )

  const getReceipt = async (donationId) => {
    try {
      const blob = await donationService.getReceipt(donationId)
      const url = window.URL.createObjectURL(blob)
      window.open(url, '_blank')
    } catch (error) {
      toast.error('Failed to download receipt')
    }
  }

  return {
    stats,
    statsLoading,
    history,
    historyLoading,
    leaderboard,
    leaderboardLoading,
    createDonation: createMutation.mutate,
    isCreating: createMutation.isLoading,
    getReceipt,
  }
}