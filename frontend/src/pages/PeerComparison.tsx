import { Typography, Card, Button, Space, Spin, Alert, Tabs, Row, Col, Statistic } from 'antd'
import { ArrowLeft, WarningOutlined } from '@ant-design/icons'
import { useNavigate, useParams } from 'react-router-dom'
import { usePeerComparison, useTrendData, useAnomalies } from '../hooks/useComparison'
import TrendChart from '../components/TrendChart'
import PeerComparisonTable from '../components/PeerComparisonTable'

const { Title } = Typography

export default function PeerComparison() {
  const navigate = useNavigate()
  const { id: projectId } = useParams()
  const { data: comparisonData, isLoading: comparisonLoading } = usePeerComparison(projectId || '')
  const { data: trendData, isLoading: trendLoading } = useTrendData(projectId || '')
  const { data: anomaliesData, isLoading: anomaliesLoading } = useAnomalies(projectId || '')

  if (comparisonLoading || trendLoading || anomaliesLoading) {
    return <Spin size="large" style={{ display: 'block', margin: '50px auto' }} />
  }

  const anomalies = anomaliesData?.anomalies || []

  return (
    <div>
      <Space style={{ marginBottom: 16 }}>
        <Button icon={<ArrowLeft />} onClick={() => navigate(`/projects/${projectId}`)}>
          返回
        </Button>
      </Space>

      {anomalies.length > 0 && (
        <Alert
          message="发现异常"
          description={`检测到 ${anomalies.length} 个异常数据，请仔细核查。`}
          type="warning"
          icon={<WarningOutlined />}
          showIcon
          closable
          style={{ marginBottom: 16 }}
        />
      )}

      <Card title="同行对比分析" style={{ marginBottom: 16 }}>
        <Tabs
          defaultActiveKey="comparison"
          items={[
            {
              key: 'comparison',
              label: '同行对比',
              children: (
                <div>
                  <Row gutter={16} style={{ marginBottom: 16 }}>
                    <Col span={6}>
                      <Statistic title="分析期间" value={comparisonData?.period} />
                    </Col>
                    <Col span={6}>
                      <Statistic title="同行数量" value={comparisonData?.peer_count} />
                    </Col>
                    <Col span={6}>
                      <Statistic title="指标数量" value={Object.keys(comparisonData?.comparison || {}).length} />
                    </Col>
                    <Col span={6}>
                      <Statistic title="异常数量" value={anomalies.length} valueStyle={{ color: anomalies.length > 0 ? '#cf1322' : undefined }} />
                    </Col>
                  </Row>

                  <PeerComparisonTable
                    data={comparisonData?.comparison || {}}
                    metricDefinitions={comparisonData?.target_metrics || {}}
                  />
                </div>
              ),
            },
            {
              key: 'trend',
              label: '趋势分析',
              children: (
                <div>
                  {trendData && Object.entries(trendData.trend_data).map(([metricId, metricData]: [string, any]) => (
                    <Card key={metricId} style={{ marginBottom: 16 }}>
                      <TrendChart
                        data={metricData.data}
                        xField="period"
                        yField="value"
                        title={metricData.name}
                        height={250}
                      />
                    </Card>
                  ))}
                </div>
              ),
            },
            {
              key: 'anomalies',
              label: '异常检测',
              children: (
                <div>
                  {anomalies.length === 0 ? (
                    <p>未发现异常数据</p>
                  ) : (
                    <ul>
                      {anomalies.map((anomaly: any, index: number) => (
                        <li key={index}>
                          <strong>{anomaly.type}:</strong> {anomaly.message}
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              ),
            },
          ]}
        />
      </Card>
    </div>
  )
}