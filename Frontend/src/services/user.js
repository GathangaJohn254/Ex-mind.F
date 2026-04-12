export const userService = {
  getProfile: async () => ({ data: { name: 'User', email: 'user@example.com' } }),
  updateProfile: async (data) => ({ data }),
  deleteAccount: async () => ({ data: {} }),
  exportData: async () => ({ data: {} }),
};