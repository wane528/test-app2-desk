import { Typography, Card, Button, Space, Table, Spin, Tabs, Badge, message } from 'antd'
import { ArrowLeft, EditOutlined, LockOutlined } from '@ant-design/icons'
import { useNavigate, useParams } from 'react-router-dom'
import { useFacts } from '../hooks/useFacts'
import { useMetrics } from '../hooks/useMetrics'

const { Title } = Typography

export default function DataPreview() {
  const navigate = useNavigate()
  const { id: projectId } = useParams()
  const { data: factsData, isLoading: factsLoading } = useFacts(projectId || '')
  const { data: metricsData, isLoading: metricsLoading } = useMetrics(projectId || '')

  const factColumns = [
    { title: '科目', dataIndex: 'metric_id', key: 'metric_id' },
    { title: '期间', dataIndex: 'period', key: 'period' },
    {
      title: '数值',
      dataIndex: 'value',
      key: 'value',
      render: (value: number, record: any) => {
        return `${value.toLocaleString()} ${record.unit}`
      },
    },
    { title: '来源页码', dataIndex: 'source_page', key: 'source_page' },
    {
      title: '状态',
      dataIndex: 'is_locked',
      key: 'is_locked',
      render: (locked: boolean) => (
        <Badge status={locked ? 'success' : 'default'} text={locked ? '已锁定' : '可编辑'} />
      ),
    },
  ]

  const metricColumns = [
    { title: '指标', dataIndex: 'name', key: 'name' },
    {
      title: '数值',
      dataIndex: 'value',
      key: 'value',
      render: (value: number, record: any) => {
        return `${value?.toFixed(2) ?? '-'} ${record.unit}`
      },
    },
    { title: '公式', dataIndex: 'formula', key: 'formula' },
    { title: '来源', dataIndex: 'sources', key: 'sources', render: (sources: string[]) => sources.join(', ') },
  ]

  if (factsLoading || metricsLoading) {
    return <Spin size="large" style={{ display: 'block', margin: '50px auto' }} />
  }

  return (
    <div>
      <Space style={{ marginBottom: 16 }}>
        <Button icon={<ArrowLeft />} onClick={() => navigate(`/projects/${projectId}`)}>
          返回
        </Button>
        <Button type="primary" icon={<EditOutlined />} disabled>
          编辑数据
        </Button>
        <Button icon={<LockOutlined />} disabled>
          锁定数据
        </Button>
      </Space>

      <Card title="数据预览" style={{ marginBottom: 16 }}>
        <Tabs
          defaultActiveKey="facts"
          items={[
            {
              key: 'facts',
              label: '原始数据 (Facts)',
              children: (
                <Table
                  columns={factColumns}
                  dataSource={factsData?.items || []}
                  rowKey="id"
                  pagination={{ pageSize: 20 }}
                />
              ),
            },
            {
              key: 'metrics',
              label: '计算指标 (Metrics)',
              children: (
                <Table
                  columns={metricColumns}
                  dataSource={Object.values(metricsData || {})}
                  rowKey="metric_id"
                  pagination={{ pageSize: 20 }}
                />
              ),
            },
          ]}
        />
      </Card>
    </div>
  )
}