/**
 * FlowMind API client — thin wrapper over axios.
 * Automatically attaches Bearer token from Zustand store.
 */
import axios from 'axios'

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export const apiClient = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
})

// Inject auth token from localStorage before each request
apiClient.interceptors.request.use((config) => {
  const raw = typeof window !== 'undefined' ? localStorage.getItem('flowmind-auth') : null
  if (raw) {
    try {
      const { state } = JSON.parse(raw)
      if (state?.token) {
        config.headers.Authorization = `Bearer ${state.token}`
      }
    } catch { /* ignore parse errors */ }
  }
  return config
})

// --- Auth ---
export const authApi = {
  register: (data: { email: string; username: string; password: string; full_name?: string }) =>
    apiClient.post('/auth/register', data),
  login: (email: string, password: string) =>
    apiClient.post('/auth/login', { email, password }),
  me: () => apiClient.get('/auth/me'),
}

// --- Contexts ---
export const contextsApi = {
  list: (params?: { archived?: boolean; project?: string; limit?: number; offset?: number }) =>
    apiClient.get('/contexts/', { params }),
  get: (id: string) => apiClient.get(`/contexts/${id}`),
  create: (data: ContextCreate) => apiClient.post('/contexts/', data),
  update: (id: string, data: Partial<ContextCreate>) => apiClient.patch(`/contexts/${id}`, data),
  delete: (id: string) => apiClient.delete(`/contexts/${id}`),
  resume: (id: string) => apiClient.post(`/contexts/${id}/resume`),
  regenerateBrief: (id: string) => apiClient.post(`/contexts/${id}/regenerate-brief`),
}

// --- Sessions ---
export const sessionsApi = {
  start: (project_name?: string) => apiClient.post('/sessions/start', { project_name }),
  end: (id: string) => apiClient.post(`/sessions/${id}/end`),
  interrupt: (id: string) => apiClient.post(`/sessions/${id}/interrupt`),
  list: () => apiClient.get('/sessions/'),
  analytics: (period_days?: number) => apiClient.get('/sessions/analytics', { params: { period_days } }),
}

// --- Snapshots ---
export const snapshotsApi = {
  create: (data: SnapshotCreate) => apiClient.post('/snapshots/', data),
  list: (contextId: string) => apiClient.get(`/snapshots/${contextId}`),
}

// Types
export interface ContextCreate {
  title: string
  project_name?: string
  branch_name?: string
  repo_url?: string
  open_files?: string[]
  recent_commands?: string[]
  git_diff_summary?: string
  linked_issues?: { id: string; title: string; url?: string }[]
  notes?: string
}

export interface SnapshotCreate {
  context_id: string
  trigger?: 'manual' | 'auto' | 'git_commit' | 'file_save' | 'task_switch'
  open_files?: string[]
  terminal_commands?: string[]
  git_status?: string
  raw_payload?: Record<string, unknown>
}
