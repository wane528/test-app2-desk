import { describe, it, expect, vi, beforeEach } from 'vitest'
import { projectApi } from '../project'

// Mock axios
vi.mock('../api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}))

describe('projectApi', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('应该调用 list API', async () => {
    const mockResponse = { items: [], total: 0 }
    const { default: api } = await import('../api')
    vi.mocked(api.get).mockResolvedValue(mockResponse)

    const result = await projectApi.list(0, 20)
    expect(api.get).toHaveBeenCalledWith('/projects', { params: { skip: 0, limit: 20 } })
    expect(result).toEqual(mockResponse)
  })

  it('应该调用 get API', async () => {
    const mockResponse = { id: '1', name: 'Test Project' }
    const { default: api } = await import('../api')
    vi.mocked(api.get).mockResolvedValue(mockResponse)

    const result = await projectApi.get('1')
    expect(api.get).toHaveBeenCalledWith('/projects/1')
    expect(result).toEqual(mockResponse)
  })

  it('应该调用 create API', async () => {
    const mockResponse = { id: '1', name: 'New Project' }
    const { default: api } = await import('../api')
    vi.mocked(api.post).mockResolvedValue(mockResponse)

    const data = {
      name: 'New Project',
      target_company_code: '600000',
      year_start: 2021,
      year_end: 2024,
    }
    const result = await projectApi.create(data)
    expect(api.post).toHaveBeenCalledWith('/projects', data)
    expect(result).toEqual(mockResponse)
  })
})