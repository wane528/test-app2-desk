import api from './api'

export interface Fact {
  id: string
  company_id: string
  document_id: string
  period: string
  metric_id: string
  value: number
  unit: string
  currency: string
  statement_type: string
  source_page: number
  source_table_anchor: string
  is_locked: boolean
}

export const factService = {
  getFactsByProject: (projectId: string) => {
    return api.get(`/projects/${projectId}/facts`)
  },

  updateFact: (factId: string, data: Partial<Fact>) => {
    return api.put(`/facts/${factId}`, data)
  },

  lockFact: (factId: string) => {
    return api.post(`/facts/${factId}/lock`)
  },

  unlockFact: (factId: string) => {
    return api.post(`/facts/${factId}/unlock`)
  },
}