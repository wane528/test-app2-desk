import { useState } from 'react'
import { Typography, Card, Button, Space, Progress, Table, Spin, message, Modal, Tag } from 'antd'
import { ArrowLeft, CloudDownloadOutlined, FileSearchOutlined, EyeOutlined, DatabaseOutlined, BarChartOutlined } from '@ant-design/icons'
import { useNavigate, useParams } from 'react-router-dom'
import { useProject, useProjectDocuments, useCrawlDocuments } from '../hooks/useProjects'
import { useProjectDocuments as useDocs } from '../hooks/useDocuments'
import PdfViewer from '../components/PdfViewer'
import type { Document } from '../services/document'

const { Title, Paragraph } = Typography

export default function ProjectDetail() {
  const navigate = useNavigate()
  const { id: projectId } = useParams()
  const [previewModalOpen, setPreviewModalOpen] = useState(false)
  const [previewFileUrl, setPreviewFileUrl] = useState<string>('')

  const { data: project, isLoading: projectLoading } = useProject(projectId || '')
  const { data: documentsData, isLoading: docsLoading } = useDocs(projectId || '')
  const crawlDocuments = useCrawlDocuments()

  const documentColumns = [
    { title: '公司', dataIndex: 'company_id', key: 'company_id' },
    { title: '报告期', dataIndex: 'report_period', key: 'report_period' },
    { title: '来源', dataIndex: 'source', key: 'source' },
    {
      title: '解析状态',
      dataIndex: 'parse_status',
      key: 'parse_status',
      render: (status: string) => {
        const statusMap: Record<string, { text: string; color: string; percent: number }> = {
          pending: { text: '待解析', color: 'default', percent: 0 },
          parsing: { text: '解析中', color: 'processing', percent: 50 },
          parsed: { text: '已完成', color: 'success', percent: 100 },
          failed: { text: '失败', color: 'error', percent: 0 },
        }
        const { text, color, percent } = statusMap[status] || { text: status, color: 'default', percent: 0 }
        return (
          <Space>
            <Tag color={color}>{text}</Tag>
            {status === 'parsing' && <Progress percent={percent} size="small" />}
          </Space>
        )
      },
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: Document) => (
        <Space>
          <Button
            type="link"
            icon={<EyeOutlined />}
            onClick={() => handlePreview(record)}
            disabled={!record.file_path}
          >
            预览
          </Button>
          {record.parse_status === 'parsed' && (
            <Button
              type="link"
              icon={<DatabaseOutlined />}
              onClick={() => navigate(`/projects/${projectId}/data-preview`)}
            >
              数据
            </Button>
          )}
        </Space>
      ),
    },
  ]

  const handleCrawl = async () => {
    try {
      await crawlDocuments.mutateAsync({
        projectId: projectId || '',
        data: { sources: ['CNINFO'] },
      })
      message.success('抓取任务已提交')
    } catch (error) {
      message.error('抓取失败')
    }
  }

  const handlePreview = (document: Document) => {
    if (document.file_path) {
      setPreviewFileUrl(`/api/v1/documents/${document.id}/preview`)
      setPreviewModalOpen(true)
    }
  }

  if (projectLoading || docsLoading) {
    return <Spin size="large" style={{ display: 'block', margin: '50px auto' }} />
  }

  const hasParsedData = documentsData?.items.some((doc: Document) => doc.parse_status === 'parsed')

  return (
    <div>
      <Space style={{ marginBottom: 16 }}>
        <Button icon={<ArrowLeft />} onClick={() => navigate('/')}>
          返回
        </Button>
        <Button
          type="primary"
          icon={<CloudDownloadOutlined />}
          onClick={handleCrawl}
          loading={crawlDocuments.isPending}
        >
          抓取年报
        </Button>
        {hasParsedData && (
          <>
            <Button
              icon={<DatabaseOutlined />}
              onClick={() => navigate(`/projects/${projectId}/data-preview`)}
            >
              数据预览
            </Button>
            <Button
              icon={<BarChartOutlined />}
              onClick={() => navigate(`/projects/${projectId}/comparison`)}
            >
              同行对比
            </Button>
          </>
        )}
        <Button icon={<FileSearchOutlined />} disabled>
          生成报告
        </Button>
      </Space>

      <Card title="项目信息" style={{ marginBottom: 16 }}>
        <Title level={4}>{project?.name}</Title>
        <Paragraph>目标公司代码：{project?.target_company_id}</Paragraph>
        <Paragraph>年度区间：{project?.year_start} - {project?.year_end}</Paragraph>
        <Paragraph>同行公司：{(project?.peer_company_codes || []).join(', ')}</Paragraph>
      </Card>

      <Card title="文档列表">
        <Table
          columns={documentColumns}
          dataSource={documentsData?.items || []}
          rowKey="id"
          pagination={false}
        />
      </Card>

      <Modal
        title="PDF 预览"
        open={previewModalOpen}
        onCancel={() => setPreviewModalOpen(false)}
        footer={null}
        width={900}
        style={{ top: 20 }}
      >
        <PdfViewer fileUrl={previewFileUrl} />
      </Modal>
    </div>
  )
}