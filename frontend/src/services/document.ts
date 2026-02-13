import api from './api'

export interface Document {
  id: string
  project_id: string
  company_id: string
  report_period: string
  report_type: string
  source?: string
  source_url?: string
  file_path?: string
  file_hash?: string
  file_size?: number
  announce_date?: string
  is_latest: boolean
  parse_status: string
  created_at: string
}

export interface CrawlRequest {
  sources: string[]
}

export interface CrawlResponse {
  task_id: string
  status: string
  message: string
}

export const documentApi = {
  listByProject: async (projectId: string): Promise<{ items: Document[]; total: number }> => {
    return api.get(`/documents/project/${projectId}`)
  },

  get: async (id: string): Promise<Document> => {
    return api.get(`/documents/${id}`)
  },

  crawl: async (projectId: string, data: CrawlRequest): Promise<CrawlResponse> => {
    return api.post(`/documents/project/${projectId}/crawl`, data)
  },

  parse: async (documentId: string): Promise<{ task_id: string; status: string; message: string }> => {
    return api.post(`/documents/${documentId}/parse`)
  },
}