import { Table, Progress, Tag, Tooltip } from 'antd'
import { RiseOutlined, FallOutlined, MinusOutlined } from '@ant-design/icons'

interface ComparisonData {
  target_value: number
  peer_mean: number
  peer_median: number
  peer_max: number
  peer_min: number
  rank: number
  percentile: number
  peer_count: number
}

interface PeerComparisonTableProps {
  data: Record<string, ComparisonData>
  metricDefinitions: Record<string, { name: string; unit: string }>
}

export default function PeerComparisonTable({ data, metricDefinitions }: PeerComparisonTableProps) {
  const columns = [
    {
      title: '指标',
      dataIndex: 'metric_id',
      key: 'metric_id',
      render: (metricId: string) => metricDefinitions[metricId]?.name || metricId,
      fixed: 'left' as const,
      width: 150,
    },
    {
      title: '目标公司',
      dataIndex: 'target_value',
      key: 'target_value',
      render: (value: number, record: any) => {
        const unit = metricDefinitions[record.metric_id]?.unit || ''
        return `${value?.toFixed(2) ?? '-'} ${unit}`
      },
    },
    {
      title: '同行均值',
      dataIndex: 'peer_mean',
      key: 'peer_mean',
      render: (value: number, record: any) => {
        const unit = metricDefinitions[record.metric_id]?.unit || ''
        return `${value?.toFixed(2) ?? '-'} ${unit}`
      },
    },
    {
      title: '同行中位数',
      dataIndex: 'peer_median',
      key: 'peer_median',
      render: (value: number, record: any) => {
        const unit = metricDefinitions[record.metric_id]?.unit || ''
        return `${value?.toFixed(2) ?? '-'} ${unit}`
      },
    },
    {
      title: '同行范围',
      key: 'range',
      render: (_: any, record: any) => {
        const unit = metricDefinitions[record.metric_id]?.unit || ''
        return `${record.peer_min?.toFixed(2) ?? '-'} - ${record.peer_max?.toFixed(2) ?? '-'} ${unit}`
      },
    },
    {
      title: '排名',
      dataIndex: 'rank',
      key: 'rank',
      render: (rank: number, record: any) => {
        if (!rank) return '-'
        return `${rank} / ${record.peer_count}`
      },
    },
    {
      title: '百分位',
      dataIndex: 'percentile',
      key: 'percentile',
      render: (percentile: number) => {
        if (!percentile) return '-'

        let color = 'default'
        let icon = <MinusOutlined />

        if (percentile >= 75) {
          color = 'success'
          icon = <RiseOutlined />
        } else if (percentile >= 50) {
          color = 'processing'
          icon = <RiseOutlined />
        } else if (percentile >= 25) {
          color = 'warning'
          icon = <FallOutlined />
        } else {
          color = 'error'
          icon = <FallOutlined />
        }

        return (
          <Tooltip title={`超过 ${percentile.toFixed(1)}% 的同行`}>
            <Tag icon={icon} color={color}>
              {percentile.toFixed(1)}%
            </Tag>
          </Tooltip>
        )
      },
    },
  ]

  const dataSource = Object.entries(data).map(([metricId, comparisonData]) => ({
    metric_id: metricId,
    ...comparisonData,
  }))

  return (
    <Table
      columns={columns}
      dataSource={dataSource}
      rowKey="metric_id"
      pagination={{ pageSize: 10 }}
      scroll={{ x: 900 }}
      size="middle"
    />
  )
}