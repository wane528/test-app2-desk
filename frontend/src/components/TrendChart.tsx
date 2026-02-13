import { Line } from '@ant-design/charts'
import type { DataItem } from '@ant-design/charts'

interface TrendChartProps {
  data: DataItem[]
  xField: string
  yField: string
  seriesField?: string
  height?: number
  title?: string
}

export default function TrendChart({
  data,
  xField = 'period',
  yField = 'value',
  seriesField,
  height = 300,
  title,
}: TrendChartProps) {
  const config = {
    data,
    xField,
    yField,
    seriesField,
    smooth: true,
    point: {
      size: 5,
      shape: 'diamond',
    },
    tooltip: {
      formatter: (datum: any) => {
        return {
          name: seriesField ? datum[seriesField] : title,
          value: `${datum[yField]?.toFixed(2) ?? '-'} ${datum.unit || ''}`,
        }
      },
    },
    xAxis: {
      label: {
        formatter: (v: string) => v,
      },
    },
    yAxis: {
      label: {
        formatter: (v: string) => v,
      },
    },
  }

  return (
    <div>
      {title && <h4 style={{ marginBottom: 16 }}>{title}</h4>}
      <Line {...config} height={height} />
    </div>
  )
}