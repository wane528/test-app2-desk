import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { documentApi, CrawlRequest } from '../services/document'

export function useProjectDocuments(projectId: string) {
  return useQuery({
    queryKey: ['documents', projectId],
    queryFn: () => documentApi.listByProject(projectId),
    enabled: !!projectId,
  })
}

export function useCrawlDocuments() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ projectId, data }: { projectId: string; data: CrawlRequest }) =>
      documentApi.crawl(projectId, data),
    onSuccess: (_, { projectId }) => {
      queryClient.invalidateQueries({ queryKey: ['documents', projectId] })
    },
  })
}