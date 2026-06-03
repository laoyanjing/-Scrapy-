import React, { useState, useEffect } from 'react';
import {
  Card, List, Tag, Space, Typography, Spin, message,
  Empty, Button, Drawer, Descriptions, Divider, Popconfirm
} from 'antd';
import {
  CalendarOutlined, EnvironmentOutlined, DollarOutlined,
  StarFilled, DeleteOutlined, FileTextOutlined
} from '@ant-design/icons';
import api from '../services/api';
import { getAnnouncementDetail } from '../services/api';

const { Title, Text, Paragraph } = Typography;

function FavoritePage() {
  const [favorites, setFavorites] = useState([]);
  const [loading, setLoading] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [detailData, setDetailData] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);

  useEffect(() => {
    fetchFavorites();
  }, []);

  const fetchFavorites = async () => {
    setLoading(true);
    try {
      const data = await api.get('/users/favorites/');
      setFavorites(data.results || data || []);
    } catch (e) {
      message.error('加载收藏失败');
    } finally {
      setLoading(false);
    }
  };

  const handleRemove = async (id) => {
    try {
      await api.delete(`/users/favorites/${id}/`);
      message.success('已取消收藏');
      fetchFavorites();
    } catch (e) {
      message.error('操作失败');
    }
  };

  const handleViewDetail = async (announcementId) => {
    setDrawerOpen(true);
    setDetailData(null);
    setDetailLoading(true);
    try {
      const data = await getAnnouncementDetail(announcementId);
      setDetailData(data);
    } catch (e) {
      message.error('加载详情失败');
    } finally {
      setDetailLoading(false);
    }
  };

  const getTypeColor = (type) => {
    const colors = { '货物': 'blue', '服务': 'green', '工程': 'orange' };
    return colors[type] || 'default';
  };

  return (
    <div>
      <Title level={2}>
        <StarFilled style={{ color: '#faad14', marginRight: 8 }} />
        我的收藏
      </Title>

      <Spin spinning={loading}>
        {favorites.length === 0 && !loading ? (
          <Empty description="暂无收藏，在公告详情页点击收藏按钮添加" />
        ) : (
          <List
            dataSource={favorites}
            renderItem={(item) => {
              const ann = item.announcement_detail || item;
              return (
                <Card style={{ marginBottom: 16 }} hoverable>
                  <Space direction="vertical" size="small" style={{ width: '100%' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                      <Title
                        level={4}
                        style={{ margin: 0, color: '#1677ff', cursor: 'pointer', flex: 1 }}
                        onClick={() => handleViewDetail(item.announcement || ann.id)}
                      >
                        <FileTextOutlined style={{ marginRight: 8 }} />
                        {item.announcement_title || ann.title}
                      </Title>
                      <Popconfirm title="确认取消收藏？" onConfirm={() => handleRemove(item.id)}>
                        <Button
                          size="small"
                          danger
                          icon={<DeleteOutlined />}
                          style={{ marginLeft: 12, flexShrink: 0 }}
                        >
                          取消收藏
                        </Button>
                      </Popconfirm>
                    </div>
                    <Space wrap>
                      {(item.announcement_type || ann.procurement_type) && (
                        <Tag color={getTypeColor(item.announcement_type || ann.procurement_type)}>
                          {item.announcement_type || ann.procurement_type}
                        </Tag>
                      )}
                      {(item.announcement_region || ann.region) && (
                        <Tag icon={<EnvironmentOutlined />}>
                          {item.announcement_region || ann.region}
                        </Tag>
                      )}
                      {(item.announcement_budget || ann.budget_amount) && (
                        <Tag icon={<DollarOutlined />} color="red">
                          预算: {item.announcement_budget || ann.budget_amount}万元
                        </Tag>
                      )}
                    </Space>
                    <Space>
                      <Text type="secondary">
                        <CalendarOutlined /> 发布：{item.announcement_publish_time || ann.publish_time}
                      </Text>
                      <Text type="secondary">|</Text>
                      <Text type="secondary">
                        <StarFilled style={{ color: '#faad14' }} /> 收藏于：{item.created_at}
                      </Text>
                    </Space>
                  </Space>
                </Card>
              );
            }}
          />
        )}
      </Spin>

      {/* 公告详情抽屉 */}
      <Drawer
        title="公告详情"
        placement="right"
        width={700}
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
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
                <Descriptions.Item label="来源网站">{detailData.source || '—'}</Descriptions.Item>
                <Descriptions.Item label="发布时间">{detailData.publish_time || '—'}</Descriptions.Item>
              </Descriptions>
              <Divider>公告正文</Divider>
              <Paragraph style={{ whiteSpace: 'pre-wrap', lineHeight: 1.8 }}>
                {detailData.content || '暂无正文内容'}
              </Paragraph>
            </div>
          ) : (
            !detailLoading && <Text type="secondary">暂无详情数据</Text>
          )}
        </Spin>
      </Drawer>
    </div>
  );
}

export default FavoritePage;
