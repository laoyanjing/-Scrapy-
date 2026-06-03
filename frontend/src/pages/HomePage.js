import React, { useState, useEffect } from 'react';
import {
  Card, List, Tag, Space, Typography, Spin, message,
  Row, Col, Statistic, Drawer, Descriptions, Divider,
  Pagination, Button, Tooltip
} from 'antd';
import {
  CalendarOutlined, EnvironmentOutlined, DollarOutlined,
  FileTextOutlined, StarOutlined, StarFilled, ThunderboltOutlined
} from '@ant-design/icons';
import { getAnnouncements, getAnnouncementDetail } from '../services/api';
import api from '../services/api';

const { Title, Text, Paragraph } = Typography;
const PAGE_SIZE = 10;

function HomePage({ currentUser }) {
  const [announcements, setAnnouncements] = useState([]);
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState({ count: 0 });
  const [currentPage, setCurrentPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [detailData, setDetailData] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [isFavorited, setIsFavorited] = useState(false);
  const [favoriteId, setFavoriteId] = useState(null);
  const [llmLoading, setLlmLoading] = useState(false);
  const [llmResult, setLlmResult] = useState(null);

  useEffect(() => {
    fetchAnnouncements(currentPage);
  }, [currentPage]);

  const fetchAnnouncements = async (page) => {
    setLoading(true);
    try {
      const data = await getAnnouncements({ page, page_size: PAGE_SIZE });
      setAnnouncements(data.results || []);
      setTotal(data.count || 0);
      setStats({ count: data.count || 0 });
    } catch (error) {
      message.error('加载数据失败');
    } finally {
      setLoading(false);
    }
  };

  const handlePageChange = (page) => {
    setCurrentPage(page);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleViewDetail = async (id) => {
    setDrawerOpen(true);
    setDetailData(null);
    setDetailLoading(true);
    setIsFavorited(false);
    setFavoriteId(null);
    setLlmResult(null);
    try {
      const data = await getAnnouncementDetail(id);
      setDetailData(data);
      if (currentUser) {
        try {
          const favRes = await api.get(`/users/favorites/check/?announcement_id=${id}`);
          setIsFavorited(favRes.is_favorited);
          if (favRes.is_favorited) {
            const favList = await api.get('/users/favorites/');
            const found = (favList.results || favList).find(f => f.announcement === id);
            if (found) setFavoriteId(found.id);
          }
        } catch (e) {}
      }
    } catch (e) {
      message.error('加载详情失败');
    } finally {
      setDetailLoading(false);
    }
  };

  const handleToggleFavorite = async () => {
    if (!currentUser) { message.warning('请先登录'); return; }
    if (!detailData) return;
    try {
      if (isFavorited) {
        await api.delete(`/users/favorites/${favoriteId}/`);
        setIsFavorited(false);
        setFavoriteId(null);
        message.success('已取消收藏');
      } else {
        const res = await api.post('/users/favorites/', { announcement: detailData.id });
        setIsFavorited(true);
        setFavoriteId(res.id);
        message.success('收藏成功');
      }
    } catch (e) {
      message.error('操作失败');
    }
  };

  const handleLlmParse = async () => {
    if (!detailData) return;
    setLlmLoading(true);
    setLlmResult(null);
    try {
      const res = await api.post(`/announcements/${detailData.id}/parse_with_llm/`);
      setLlmResult(res.data || res);
      message.success('AI解析完成');
      const updated = await getAnnouncementDetail(detailData.id);
      setDetailData(updated);
    } catch (e) {
      message.error('解析失败');
    } finally {
      setLlmLoading(false);
    }
  };

  const getTypeColor = (type) => {
    const colors = { '货物': 'blue', '服务': 'green', '工程': 'orange' };
    return colors[type] || 'default';
  };

  return (
    <div>
      <Title level={2}>最新采购公告</Title>
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={8}>
          <Card><Statistic title="公告总数" value={stats.count} suffix="条" /></Card>
        </Col>
        <Col span={8}>
          <Card><Statistic title="今日新增" value={0} suffix="条" /></Card>
        </Col>
        <Col span={8}>
          <Card><Statistic title="系统状态" value="运行中" valueStyle={{ color: '#3f8600' }} /></Card>
        </Col>
      </Row>

      <Spin spinning={loading}>
        <List
          dataSource={announcements}
          renderItem={(item) => (
            <Card style={{ marginBottom: 16, cursor: 'pointer' }} hoverable onClick={() => handleViewDetail(item.id)}>
              <Space direction="vertical" size="small" style={{ width: '100%' }}>
                <Title level={4} style={{ margin: 0, color: '#1677ff' }}>
                  <FileTextOutlined style={{ marginRight: 8 }} />{item.title}
                </Title>
                <Space wrap>
                  {item.procurement_type && <Tag color={getTypeColor(item.procurement_type)}>{item.procurement_type}</Tag>}
                  {item.region && <Tag icon={<EnvironmentOutlined />}>{item.region}</Tag>}
                  {item.budget_amount && <Tag icon={<DollarOutlined />} color="red">预算: {item.budget_amount}万元</Tag>}
                </Space>
                <Space>
                  <Text type="secondary"><CalendarOutlined /> {item.publish_time}</Text>
                  <Text type="secondary">|</Text>
                  <Text type="secondary">来源: {item.source}</Text>
                  <Text type="secondary">|</Text>
                  <Text type="secondary">浏览: {item.view_count || 0}次</Text>
                </Space>
              </Space>
            </Card>
          )}
          locale={{ emptyText: '暂无数据' }}
        />
        {total > PAGE_SIZE && (
          <div style={{ textAlign: 'center', marginTop: 16, marginBottom: 8 }}>
            <Pagination current={currentPage} total={total} pageSize={PAGE_SIZE}
              onChange={handlePageChange} showSizeChanger={false} showTotal={t => `共 ${t} 条`} />
          </div>
        )}
      </Spin>

      <Drawer
        title={
          <Space>
            <span>公告详情</span>
            {detailData && currentUser && (
              <Tooltip title={isFavorited ? '取消收藏' : '收藏公告'}>
                <Button
                  type="text"
                  icon={isFavorited ? <StarFilled style={{ color: '#faad14' }} /> : <StarOutlined />}
                  onClick={handleToggleFavorite}
                >
                  {isFavorited ? '已收藏' : '收藏'}
                </Button>
              </Tooltip>
            )}
            {detailData && (
              <Button
                type="primary" size="small"
                icon={<ThunderboltOutlined />}
                loading={llmLoading}
                onClick={handleLlmParse}
                disabled={detailData?.llm_parsed && !llmResult}
              >
                {detailData?.llm_parsed ? 'AI已解析' : 'AI智能解析'}
              </Button>
            )}
          </Space>
        }
        placement="right" width={700} open={drawerOpen} onClose={() => setDrawerOpen(false)}
      >
        <Spin spinning={detailLoading}>
          {detailData ? (
            <div>
              <Title level={4}>{detailData.title}</Title>
              <Divider />
              <Descriptions column={2} bordered size="small">
                <Descriptions.Item label="采购类别">
                  {detailData.procurement_type
                    ? <Tag color={getTypeColor(detailData.procurement_type)}>{detailData.procurement_type}</Tag>
                    : '—'}
                </Descriptions.Item>
                <Descriptions.Item label="所属地区">{detailData.region || '—'}</Descriptions.Item>
                <Descriptions.Item label="预算金额">
                  {detailData.budget_amount ? `${detailData.budget_amount} 万元` : '—'}
                </Descriptions.Item>
                <Descriptions.Item label="投标截止时间">{detailData.bidding_deadline || '—'}</Descriptions.Item>
                <Descriptions.Item label="联系人">{detailData.contact_person || '—'}</Descriptions.Item>
                <Descriptions.Item label="联系电话">{detailData.contact_phone || '—'}</Descriptions.Item>
                <Descriptions.Item label="联系邮箱" span={2}>{detailData.contact_email || '—'}</Descriptions.Item>
                <Descriptions.Item label="资质要求" span={2}>{detailData.qualification || '—'}</Descriptions.Item>
                <Descriptions.Item label="发布时间">{detailData.publish_time || '—'}</Descriptions.Item>
                <Descriptions.Item label="来源网站">{detailData.source || '—'}</Descriptions.Item>
              </Descriptions>
              {llmResult && (
                <>
                  <Divider>AI解析结果</Divider>
                  <Descriptions column={2} bordered size="small">
                    {Object.entries(llmResult).map(([k, v]) => v && (
                      <Descriptions.Item key={k} label={k}>{String(v)}</Descriptions.Item>
                    ))}
                  </Descriptions>
                </>
              )}
              <Divider>公告正文</Divider>
              <Paragraph style={{ whiteSpace: 'pre-wrap', lineHeight: 1.8 }}>
                {detailData.content || '暂无正文内容'}
              </Paragraph>
            </div>
          ) : (!detailLoading && <Text type="secondary">暂无详情数据</Text>)}
        </Spin>
      </Drawer>
    </div>
  );
}

export default HomePage;
