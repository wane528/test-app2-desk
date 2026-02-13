import { useQuery } from '@tanstack/react-query'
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

export interface FactsResponse {
  items: Fact[]
  total: number
}

export const useFacts = (projectId: string) => {
  return useQuery({
    queryKey: ['facts', projectId],
    queryFn: () => api.get<FactsResponse>(`/projects/${projectId}/facts`).then((res) => res.data),
    enabled: !!projectId,
  })
}

export const useMetrics = (projectId: string) => {
  return useQuery({
    queryKey: ['metrics', projectId],
    queryFn: () => api.get(`/projects/${projectId}/metrics`).then((res) => res.data),
    enabled: !!projectId,
  })
}