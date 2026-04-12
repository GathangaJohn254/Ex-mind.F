import api from './api'

export const reportsService = {
  generateReport: async (reportType, startDate, endDate, format = 'json', filters = {}) => {
    const response = await api.post('/reports', {
      report_type: reportType,
      start_date: startDate,
      end_date: endDate,
      format,
      filters,
    })
    return response.data
  },

  getReports: async (page = 1, perPage = 20, type = null) => {
    const params = { page, per_page: perPage }
    if (type) params.type = type
    const response = await api.get('/reports', { params })
    return response.data
  },

  downloadReport: async (reportId) => {
    const response = await api.get(`/reports/${reportId}/download`, {
      responseType: 'blob',
    })
    return response.data
  },
}