import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useNavigate, useLocation } from 'react-router-dom';
import { Layout, Menu, Button, Space, Typography, message, Dropdown } from 'antd';
import {
  HomeOutlined, SearchOutlined, BarChartOutlined,
  UserOutlined, LogoutOutlined, BellOutlined, StarOutlined, DownOutlined
} from '@ant-design/icons';
import HomePage from './pages/HomePage';
import SearchPage from './pages/SearchPage';
import StatsPage from './pages/StatsPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import AlertPage from './pages/AlertPage';
import FavoritePage from './pages/FavoritePage';
import { getUserProfile, logout } from './services/api';
import './App.css';

const { Header, Content, Footer } = Layout;
const { Text } = Typography;

function AppContent() {
  const [currentUser, setCurrentUser] = useState(null);
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    getUserProfile()
      .then(data => setCurrentUser(data))
      .catch(() => setCurrentUser(null));
  }, []);

  const handleLogout = async () => {
    try { await logout(); } catch (e) {}
    setCurrentUser(null);
    message.success('已退出登录');
    navigate('/');
  };

  const getSelectedKey = () => {
    if (location.pathname === '/') return 'home';
    if (location.pathname === '/search') return 'search';
    if (location.pathname === '/stats') return 'stats';
    if (location.pathname === '/alerts') return 'alerts';
    return '';
  };

  const userMenuItems = [
    {
      key: 'favorites',
      icon: <StarOutlined />,
      label: <Link to="/favorites">我的收藏</Link>,
    },
    { type: 'divider' },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      danger: true,
      onClick: handleLogout,
    },
  ];

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', flex: 1 }}>
          <div style={{ color: 'white', fontSize: '18px', fontWeight: 'bold', marginRight: 40, whiteSpace: 'nowrap' }}>
            政府采购信息智能分析平台
          </div>
          <Menu
            theme="dark"
            mode="horizontal"
            selectedKeys={[getSelectedKey()]}
            style={{ flex: 1, minWidth: 0 }}
          >
            <Menu.Item key="home" icon={<HomeOutlined />}>
              <Link to="/">首页</Link>
            </Menu.Item>
            <Menu.Item key="search" icon={<SearchOutlined />}>
              <Link to="/search">高级检索</Link>
            </Menu.Item>
            <Menu.Item key="stats" icon={<BarChartOutlined />}>
              <Link to="/stats">数据分析</Link>
            </Menu.Item>
            {currentUser && (
              <Menu.Item key="alerts" icon={<BellOutlined />}>
                <Link to="/alerts">商机预警</Link>
              </Menu.Item>
            )}
          </Menu>
        </div>

        <div style={{ marginLeft: 24, whiteSpace: 'nowrap' }}>
          {currentUser ? (
            <Dropdown menu={{ items: userMenuItems }} placement="bottomRight">
              <Space style={{ cursor: 'pointer', color: 'white' }}>
                <UserOutlined />
                <Text style={{ color: 'white' }}>{currentUser.username}</Text>
                <DownOutlined style={{ fontSize: 10, color: 'rgba(255,255,255,0.65)' }} />
              </Space>
            </Dropdown>
          ) : (
            <Space>
              <Button type="text" style={{ color: 'rgba(255,255,255,0.85)' }}>
                <Link to="/login" style={{ color: 'inherit' }}>登录</Link>
              </Button>
              <Button type="primary" size="small">
                <Link to="/register" style={{ color: 'inherit' }}>注册</Link>
              </Button>
            </Space>
          )}
        </div>
      </Header>

      <Content style={{ padding: '24px 50px' }}>
        <Routes>
          <Route path="/" element={<HomePage currentUser={currentUser} />} />
          <Route path="/search" element={<SearchPage currentUser={currentUser} />} />
          <Route path="/stats" element={<StatsPage />} />
          <Route path="/login" element={<LoginPage onLoginSuccess={setCurrentUser} />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/alerts" element={<AlertPage />} />
          <Route path="/favorites" element={<FavoritePage />} />
        </Routes>
      </Content>

      <Footer style={{ textAlign: 'center' }}>
        政府采购信息智能分析平台 ©2026 Created by 劳晏靖
      </Footer>
    </Layout>
  );
}

function App() {
  return (
    <Router>
      <AppContent />
    </Router>
  );
}

export default App;