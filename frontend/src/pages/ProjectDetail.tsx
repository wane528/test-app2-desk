import { Typography, Card, Button, Space, Progress, Table } from 'antd'
import { ArrowLeft, CloudDownloadOutlined, FileSearchOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'

const { Title, Paragraph } = Typography

export default function ProjectDetail() {
  const navigate = useNavigate()

  const documentColumns = [
    { title: '公司', dataIndex: 'company_name', key: 'company_name' },
    { title: '报告期', dataIndex: 'report_period', key: 'report_period' },
    { title: '来源', dataIndex: 'source', key: 'source' },
    {
      title: '解析状态',
      dataIndex: 'parse_status',
      key: 'parse_status',
      render: (status: string) => {
        const statusMap: Record<string, { text: string; percent: number }> = {
          pending: { text: '待解析', percent: 0 },
          parsing: { text: '解析中', percent: 50 },
          parsed: { text: '已完成', percent: 100 },
          failed: { text: '失败', percent: 0 },
        }
        const { text, percent } = statusMap[status] || { text: status, percent: 0 }
        return (
          <Space>
            <span>{text}</span>
            {status === 'parsing' && <Progress percent={percent} size="small" />}
          </Space>
        )
      },
    },
  ]

  return (
    <div>
      <Space style={{ marginBottom: 16 }}>
        <Button icon={<ArrowLeft />} onClick={() => navigate('/')}>
          返回
        </Button>
        <Button type="primary" icon={<CloudDownloadOutlined />}>
          抓取年报
        </Button>
        <Button icon={<FileSearchOutlined />} disabled>
          生成报告
        </Button>
      </Space>

      <Card title="项目信息" style={{ marginBottom: 16 }}>
        <Title level={4}>XX公司2024年报分析</Title>
        <Paragraph>目标公司：浦发银行 (600000)</Paragraph>
        <Paragraph>年度区间：2021 - 2024</Paragraph>
        <Paragraph>同行公司：招商银行、工商银行、建设银行</Paragraph>
      </Card>

      <Card title="文档列表">
        <Table
          columns={documentColumns}
          // dataSource={documents}
          rowKey="id"
          pagination={false}
        />
      </Card>
    </div>
  )
}