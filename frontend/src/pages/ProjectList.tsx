import { useState } from 'react'
import { Button, Table, Space, Modal, Form, Input, InputNumber, Select, message } from 'antd'
import { PlusOutlined } from '@ant-design/icons'

interface Project {
  id: string
  name: string
  target_company_id: string
  year_start: number
  year_end: number
  status: string
  created_at: string
}

export default function ProjectList() {
  const [isModalOpen, setIsModalOpen] = useState(false)
  const [form] = Form.useForm()

  const columns = [
    { title: '项目名称', dataIndex: 'name', key: 'name' },
    { title: '目标公司', dataIndex: 'target_company_id', key: 'target_company_id' },
    {
      title: '年度区间',
      key: 'years',
      render: (_: any, record: Project) => `${record.year_start} - ${record.year_end}`,
    },
    { title: '状态', dataIndex: 'status', key: 'status' },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (date: string) => new Date(date).toLocaleDateString(),
    },
  ]

  const handleCreate = async (values: any) => {
    try {
      // TODO: 调用创建项目 API
      console.log('创建项目:', values)
      message.success('项目创建成功')
      setIsModalOpen(false)
      form.resetFields()
    } catch (error) {
      message.error('创建失败')
    }
  }

  return (
    <div>
      <div style={{ marginBottom: 16 }}>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setIsModalOpen(true)}>
          创建项目
        </Button>
      </div>

      <Table
        columns={columns}
        // dataSource={projects}
        rowKey="id"
        onRow={(record) => ({
          onClick: () => {
            // TODO: 跳转到项目详情
            console.log('点击项目:', record.id)
          },
        })}
      />

      <Modal
        title="创建项目"
        open={isModalOpen}
        onCancel={() => setIsModalOpen(false)}
        onOk={() => form.submit()}
      >
        <Form form={form} layout="vertical" onFinish={handleCreate}>
          <Form.Item
            label="项目名称"
            name="name"
            rules={[{ required: true, message: '请输入项目名称' }]}
          >
            <Input placeholder="例如：XX公司2024年报分析" />
          </Form.Item>
          <Form.Item
            label="目标公司代码"
            name="target_company_code"
            rules={[{ required: true, message: '请输入公司代码' }]}
          >
            <Input placeholder="例如：600000" />
          </Form.Item>
          <Form.Item
            label="起始年度"
            name="year_start"
            rules={[{ required: true, message: '请选择起始年度' }]}
          >
            <InputNumber min={2000} max={2100} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item
            label="结束年度"
            name="year_end"
            rules={[{ required: true, message: '请选择结束年度' }]}
          >
            <InputNumber min={2000} max={2100} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item label="同行公司代码" name="peer_company_codes">
            <Select mode="tags" placeholder="输入同行公司代码，按回车添加" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}