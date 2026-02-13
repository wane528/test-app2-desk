import { useQuery } from '@tanstack/react-query'
import api from './api'

export const usePeerComparison = (projectId: string) => {
  return useQuery({
    queryKey: ['comparison', projectId],
    queryFn: () => api.get(`/projects/${projectId}/comparison`).then((res) => res.data),
    enabled: !!projectId,
  })
}

export const useTrendData = (projectId: string) => {
  return useQuery({
    queryKey: ['trend', projectId],
    queryFn: () => api.get(`/projects/${projectId}/trend`).then((res) => res.data),
    enabled: !!projectId,
  })
}

export const useAnomalies = (projectId: string) => {
  return useQuery({
    queryKey: ['anomalies', projectId],
    queryFn: () => api.get(`/projects/${projectId}/anomalies`).then((res) => res.data),
    enabled: !!projectId,
  })
}