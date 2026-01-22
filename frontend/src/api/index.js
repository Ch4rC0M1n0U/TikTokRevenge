import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  }
})

// Intercepteurs pour gérer les erreurs
api.interceptors.response.use(
  response => response,
  error => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

// Endpoints
export const livesAPI = {
  // Comptes
  listAccounts: (isMonitored = null) => 
    api.get('/lives/accounts', { params: { is_monitored: isMonitored } }),
  
  createAccount: (data) => 
    api.post('/lives/accounts', data),
  
  // Monitoring
  startMonitoring: (username) => 
    api.post('/lives/monitor/start', { username }),
  
  stopMonitoring: (username) => 
    api.post(`/lives/monitor/stop/${username}`),
  
  getMonitorStatus: () => 
    api.get('/lives/monitor/status'),
  
  // Sessions
  listSessions: (params = {}) => 
    api.get('/lives/sessions', { params }),
  
  getSessionDetail: (sessionId) => 
    api.get(`/lives/sessions/${sessionId}`),
  
  getSessionMessages: (sessionId, params = {}) => 
    api.get(`/lives/sessions/${sessionId}/messages`, { params }),
}

export const recordingsAPI = {
  listSessionRecordings: (sessionId) => 
    api.get(`/recordings/${sessionId}`),
  
  getRecordingInfo: (recordingId) => 
    api.get(`/recordings/${recordingId}/info`),
}

export const searchAPI = {
  search: (data) => 
    api.post('/search/', data),
  
  getSessionStats: (sessionId) => 
    api.get(`/search/stats/${sessionId}`),
  
  getUserActivity: (username, limit = 100) => 
    api.get(`/search/users/${username}/activity`, { params: { limit } }),
}

export const exportsAPI = {
  createExport: (data) => 
    api.post('/exports/', data),
  
  listExports: (limit = 50) => 
    api.get('/exports/', { params: { limit } }),
  
  getExport: (exportId) => 
    api.get(`/exports/${exportId}`),
  
  downloadExport: (exportId) => 
    api.get(`/exports/${exportId}/download`, { responseType: 'blob' }),
  
  deleteExport: (exportId) => 
    api.delete(`/exports/${exportId}`),
}

export default api
