import { Outlet } from 'react-router-dom'
import { Layout as AntLayout, Menu, theme } from 'antd'
import { FolderOutlined, FileTextOutlined } from '@ant-design/icons'

const { Header, Sider, Content } = AntLayout

export default function Layout() {
  const {
    token: { colorBgContainer },
  } = theme.useToken()

  return (
    <AntLayout style={{ minHeight: '100vh' }}>
      <Sider width={200} theme="dark">
        <div style={{ height: 32, margin: 16, color: '#fff', fontSize: 16, fontWeight: 'bold' }}>
          财务年报分析
        </div>
        <Menu
          theme="dark"
          mode="inline"
          defaultSelectedKeys={['projects']}
          items={[
            {
              key: 'projects',
              icon: <FolderOutlined />,
              label: '项目列表',
            },
            {
              key: 'reports',
              icon: <FileTextOutlined />,
              label: '报告中心',
            },
          ]}
        />
      </Sider>
      <AntLayout>
        <Header style={{ padding: 0, background: colorBgContainer }} />
        <Content style={{ margin: '16px', overflow: 'auto' }}>
          <div
            style={{
              padding: 24,
              minHeight: 'calc(100vh - 64px - 32px)',
              background: colorBgContainer,
              borderRadius: 8,
            }}
          >
            <Outlet />
          </div>
        </Content>
      </AntLayout>
    </AntLayout>
  )
}