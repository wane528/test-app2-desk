import { useQuery, useMutation } from '@tanstack/react-query'
import api from './api'

export const useReport = (projectId: string) => {
  return useQuery({
    queryKey: ['report', projectId],
    queryFn: () => api.get(`/projects/${projectId}/report`).then((res) => res.data),
    enabled: !!projectId,
  })
}

export const useGenerateReport = () => {
  return useMutation({
    mutationFn: ({ projectId }: { projectId: string }) => {
      return api.post(`/projects/${projectId}/report/generate`)
    },
  })
}

export const useUpdateSection = () => {
  return useMutation({
    mutationFn: ({ sectionId, content }: { sectionId: string; content: string }) => {
      return api.put(`/reports/sections/${sectionId}`, { content })
    },
  })
}

export const useLockSection = () => {
  return useMutation({
    mutationFn: ({ sectionId, userId }: { sectionId: string; userId: string }) => {
      return api.post(`/reports/sections/${sectionId}/lock`, { userId })
    },
  })
}

export const useUnlockSection = () => {
  return useMutation({
    mutationFn: ({ sectionId, userId }: { sectionId: string; userId: string }) => {
      return api.post(`/reports/sections/${sectionId}/unlock`, { userId })
    },
  })
}

export const useExportWord = (reportId: string) => {
  return useMutation({
    mutationFn: () => {
      return api.get(`/reports/${reportId}/export/word`, {
        responseType: 'blob',
      })
    },
  })
}