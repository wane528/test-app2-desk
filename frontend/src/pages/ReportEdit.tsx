import { Typography, Card, Button, Space, Input } from 'antd'
import { ArrowLeft, SaveOutlined, LockOutlined, ExportOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'

const { Title } = Typography

export default function ReportEdit() {
  const navigate = useNavigate()

  return (
    <div>
      <Space style={{ marginBottom: 16 }}>
        <Button icon={<ArrowLeft />} onClick={() => navigate(-1)}>
          返回
        </Button>
        <Button icon={<SaveOutlined />}>保存</Button>
        <Button icon={<LockOutlined />}>锁定</Button>
        <Button type="primary" icon={<ExportOutlined />}>
          导出 Word
        </Button>
      </Space>

      <div style={{ display: 'flex', gap: 16 }}>
        {/* 左侧：报告编辑区 */}
        <div style={{ flex: 2 }}>
          <Card title="报告编辑" style={{ minHeight: 'calc(100vh - 200px)' }}>
            <Title level={2}>执行摘要</Title>
            <Input.TextArea
              rows={6}
              placeholder="在此编辑执行摘要..."
              style={{ marginBottom: 24 }}
            />

            <Title level={2}>公司概览</Title>
            <Input.TextArea
              rows={8}
              placeholder="在此编辑公司概览..."
              style={{ marginBottom: 24 }}
            />

            <Title level={2}>财务概览</Title>
            <Input.TextArea
              rows={8}
              placeholder="在此编辑财务概览..."
            />
          </Card>
        </div>

        {/* 右侧：证据面板 */}
        <div style={{ flex: 1 }}>
          <Card title="证据引用" style={{ minHeight: 'calc(100vh - 200px)' }}>
            <p>暂无证据引用</p>
          </Card>
        </div>
      </div>
    </div>
  )
}