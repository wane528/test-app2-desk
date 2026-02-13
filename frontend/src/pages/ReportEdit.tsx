import { useState } from 'react'
import { Typography, Card, Button, Space, Spin, message, Row, Col, Alert, Drawer, Tag } from 'antd'
import { ArrowLeft, SaveOutlined, LockOutlined, UnlockOutlined, DownloadOutlined, FileTextOutlined } from '@ant-design/icons'
import { useNavigate, useParams } from 'react-router-dom'
import { useReport, useGenerateReport } from '../hooks/useReport'
import ReactMarkdown from 'react-markdown'

const { Title } = Typography

export default function ReportEdit() {
  const navigate = useNavigate()
  const { id: projectId } = useParams()
  const [activeSection, setActiveSection] = useState<string | null>(null)
  const [editingContent, setEditingContent] = useState('')
  const [evidenceDrawerOpen, setEvidenceDrawerOpen] = useState(false)

  const { data: reportData, isLoading: reportLoading, refetch } = useReport(projectId || '')
  const generateReport = useGenerateReport()

  const handleGenerate = async () => {
    try {
      await generateReport.mutateAsync({ projectId: projectId || '' })
      message.success('报告生成成功')
      refetch()
    } catch (error) {
      message.error('报告生成失败')
    }
  }

  const handleSaveSection = async (sectionId: string, content: string) => {
    try {
      // TODO: 实现章节保存
      message.success('保存成功')
    } catch (error) {
      message.error('保存失败')
    }
  }

  const handleLockSection = async (sectionId: string, lock: boolean) => {
    try {
      // TODO: 实现章节锁定
      message.success(lock ? '锁定成功' : '解锁成功')
    } catch (error) {
      message.error('操作失败')
    }
  }

  const handleExportWord = async () => {
    try {
      // TODO: 实现导出
      message.success('导出成功')
    } catch (error) {
      message.error('导出失败')
    }
  }

  if (reportLoading) {
    return <Spin size="large" style={{ display: 'block', margin: '50px auto' }} />
  }

  const report = reportData
  const sections = report?.sections || []

  return (
    <div>
      <Space style={{ marginBottom: 16 }}>
        <Button icon={<ArrowLeft />} onClick={() => navigate(`/projects/${projectId}`)}>
          返回
        </Button>
        <Button
          type="primary"
          icon={<FileTextOutlined />}
          onClick={handleGenerate}
          loading={generateReport.isPending}
        >
          生成报告
        </Button>
        {sections.length > 0 && (
          <Button icon={<DownloadOutlined />} onClick={handleExportWord}>
            导出Word
          </Button>
        )}
      </Space>

      {sections.length === 0 ? (
        <Card>
          <p>暂无报告，点击"生成报告"按钮创建报告。</p>
        </Card>
      ) : (
        <>
          <Alert
            message="编辑提示"
            description="点击章节标题可展开编辑内容，锁定后的章节无法编辑。"
            type="info"
            showIcon
            closable
            style={{ marginBottom: 16 }}
          />

          <Row gutter={16}>
            <Col span={5}>
              <Card title="报告大纲" size="small">
                {sections.map((section: any, index: number) => (
                  <div
                    key={section.id}
                    onClick={() => setActiveSection(section.id)}
                    style={{
                      padding: '8px 12px',
                      cursor: 'pointer',
                      borderRadius: '4px',
                      marginBottom: '4px',
                      backgroundColor: activeSection === section.id ? '#e6f7ff' : 'transparent',
                      border: activeSection === section.id ? '1px solid #1890ff' : '1px solid transparent',
                    }}
                  >
                    <Space size="small">
                      <span>{index + 1}. {section.title}</span>
                      {section.is_locked && <LockOutlined style={{ fontSize: 12, color: '#faad14' }} />}
                    </Space>
                  </div>
                ))}
              </Card>
            </Col>

            <Col span={19}>
              {activeSection ? (
                (() => {
                  const section = sections.find((s: any) => s.id === activeSection)
                  if (!section) return null

                  return (
                    <Card
                      title={
                        <Space>
                          {section.title}
                          {section.is_locked && <Tag color="orange">已锁定</Tag>}
                        </Space>
                      }
                      extra={
                        <Space>
                          {section.is_locked ? (
                            <Button
                              icon={<UnlockOutlined />}
                              size="small"
                              onClick={() => handleLockSection(section.id, false)}
                            >
                              解锁
                            </Button>
                          ) : (
                            <>
                              <Button
                                icon={<LockOutlined />}
                                size="small"
                                onClick={() => handleLockSection(section.id, true)}
                              >
                                锁定
                              </Button>
                              <Button
                                type="primary"
                                icon={<SaveOutlined />}
                                size="small"
                                onClick={() => handleSaveSection(section.id, editingContent)}
                              >
                                保存
                              </Button>
                            </>
                          )}
                        </Space>
                      }
                    >
                      <div
                        contentEditable={!section.is_locked}
                        onInput={(e) => setEditingContent(e.currentTarget.innerHTML)}
                        style={{
                          minHeight: '300px',
                          padding: '12px',
                          border: '1px solid #d9d9d9',
                          borderRadius: '4px',
                        }}
                        dangerouslySetInnerHTML={{ __html: section.content }}
                      />
                    </Card>
                  )
                })()
              ) : (
                <Card>
                  <p>请从左侧选择章节进行编辑</p>
                </Card>
              )}
            </Col>
          </Row>
        </>
      )}

      <Drawer
        title="证据面板"
        placement="right"
        width={400}
        open={evidenceDrawerOpen}
        onClose={() => setEvidenceDrawerOpen(false)}
      >
        <p>证据列表（待实现）</p>
      </Drawer>
    </div>
  )
}