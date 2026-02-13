import api from './api'

export interface Project {
  id: string
  name: string
  target_company_id: string
  year_start: number
  year_end: number
  peer_company_codes: string[]
  focus_points: string[]
  status: string
  created_at: string
  updated_at: string
}

export interface ProjectCreate {
  name: string
  target_company_code: string
  target_company_name?: string
  year_start: number
  year_end: number
  peer_company_codes?: string[]
  focus_points?: string[]
}

export interface ProjectListResponse {
  items: Project[]
  total: number
}

export const projectApi = {
  list: async (skip = 0, limit = 20): Promise<ProjectListResponse> => {
    return api.get('/projects', { params: { skip, limit } })
  },

  get: async (id: string): Promise<Project> => {
    return api.get(`/projects/${id}`)
  },

  create: async (data: ProjectCreate): Promise<Project> => {
    return api.post('/projects', data)
  },

  update: async (id: string, data: Partial<Project>): Promise<Project> => {
    return api.put(`/projects/${id}`, data)
  },

  delete: async (id: string): Promise<void> => {
    return api.delete(`/projects/${id}`)
  },
}