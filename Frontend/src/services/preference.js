export const preferencesService = {
  getPreferences: async () => ({ data: { language: 'en', notifications: true } }),
  updatePreferences: async (data) => ({ data }),
};