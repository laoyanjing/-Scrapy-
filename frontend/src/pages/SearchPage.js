import React, { useState } from 'react';
import {
  Card, Form, Input, Select, Button, List, Tag, Space,
  Typography, Spin, Row, Col, InputNumber, DatePicker, Empty, Pagination, Drawer, Descriptions, Divider
} from 'antd';
import {
  SearchOutlined, CalendarOutlined, EnvironmentOutlined,
  DollarOutlined, ReloadOutlined, FileTextOutlined
} from '@ant-design/icons';
import { getAnnouncements, getAnnouncementDetail } from '../services/api';

const { Title, Text, Paragraph } = Typography;
const { Option } = Select;
const { RangePicker } = DatePicker;

const REGIONS = [
  '广州市', '深圳市', '珠海市', '汕头市', '佛山市', '韶关市',
  '河源市', '梅州市', '惠州市', '汕尾市', '东莞市', '中山市',
  '江门市', '阳江市', '湛江市', '茂名市', '肇庆市', '清远市',
  '潮州市', '揭州市', '云浮市',
];

function SearchPage() {
  const [form] = Form.useForm();
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [total, setTotal] = useState(0);
  const [currentPage, setCurrentPage] = useState(1);
  const [lastParams, setLastParams] = useState({});
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [detailData, setDetailData] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const PAGE_SIZE = 10;

  const getTypeColor = (type) => {
    const colors = { '货物': 'blue', '服务': 'green', '工程': 'orange' };
    return colors[type] || 'default';
  };

  const buildParams = (values, page = 1) => {
    const params = { page, page_size: PAGE_SIZE };
    if (values.keyword) params.search = values.keyword;
    if (values.region) params.region = values.region;
    if (values.procurement_type) params.procurement_type = values.procurement_type;
    if (values.min_budget) params.min_budget = values.min_budget;
    if (values.max_budget) params.max_budget = values.max_budget;
    if (values.date_range && values.date_range[0]) {
      params.start_date = values.date_range[0].format('YYYY-MM-DD');
      params.end_date = values.date_range[1].format('YYYY-MM-DD');
    }
    if (values.ordering) params.ordering = values.ordering;
    return params;
  };

  const handleSearch = async (values) => {
    setLoading(true);
    setCurrentPage(1);
    const params = buildParams(values, 1);
    setLastParams(values);
    try {
      const data = await getAnnouncements(params);
      setResults(data.results || []);
      setTotal(data.count || 0);
    } catch (e) {
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  const handlePageChange = async (page) => {
    setCurrentPage(page);
    setLoading(true);
    const params = buildParams(lastParams, page);
    try {
      const data = await getAnnouncements(params);
      setResults(data.results || []);
      setTotal(data.count || 0);
    } catch (e) {
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    form.resetFields();
    setResults([]);
    setTotal(0);
    setCurrentPage(1);
    setLastParams({});
  };

  const handleViewDetail = async (id) => {
    setDrawerOpen(true);
    setDetailData(null);
    setDetailLoading(true);
    try {
      const data = await getAnnouncementDetail(id);
      setDetailData(data);
    } catch (e) {
      setDetailData(null);
    } finally {
      setDetailLoading(false);
    }
  };

  return (
    <div>
      <Title level={2}>高级检索</Title>

      {/* 检索表单 */}
      <Card style={{ marginBottom: 24 }}>
        <Form form={form} layout="vertical" onFinish={handleSearch}>
          <Row gutter={16}>
            <Col span={24}>
              <Form.Item name="keyword" label="关键词">
                <Input
                  placeholder="输入公告标题或内容关键词，如：软件开发、设备采购"
                  prefix={<SearchOutlined />}
                  allowClear
                />
              </Form.Item>
            </Col>
          </Row>
          <Row gutter={16}>
            <Col xs={24} sm={12} md={8}>
              <Form.Item name="region" label="所属地区">
                <Select placeholder="选择地区" allowClear showSearch>
                  {REGIONS.map(r => <Option key={r} value={r}>{r}</Option>)}
                </Select>
              </Form.Item>
            </Col>
            <Col xs={24} sm={12} md={8}>
              <Form.Item name="procurement_type" label="采购类别">
                <Select placeholder="选择类别" allowClear>
                  <Option value="货物">货物</Option>
                  <Option value="服务">服务</Option>
                  <Option value="工程">工程</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col xs={24} sm={12} md={8}>
              <Form.Item name="ordering" label="排序方式">
                <Select placeholder="默认排序" allowClear>
                  <Option value="-publish_time">发布时间（最新）</Option>
                  <Option value="publish_time">发布时间（最早）</Option>
                  <Option value="-budget_amount">预算金额（最高）</Option>
                  <Option value="budget_amount">预算金额（最低）</Option>
                </Select>
              </Form.Item>
            </Col>
          </Row>
          <Row gutter={16}>
            <Col xs={24} sm={12} md={8}>
              <Form.Item label="预算范围（万元）">
                <Space>
                  <Form.Item name="min_budget" noStyle>
                    <InputNumber placeholder="最小值" min={0} style={{ width: 120 }} />
                  </Form.Item>
                  <Text type="secondary">至</Text>
                  <Form.Item name="max_budget" noStyle>
                    <InputNumber placeholder="最大值" min={0} style={{ width: 120 }} />
                  </Form.Item>
                </Space>
              </Form.Item>
            </Col>
            <Col xs={24} sm={12} md={10}>
              <Form.Item name="date_range" label="发布时间范围">
                <RangePicker style={{ width: '100%' }} />
              </Form.Item>
            </Col>
            <Col xs={24} sm={12} md={6} style={{ display: 'flex', alignItems: 'flex-end', paddingBottom: 24 }}>
              <Space>
                <Button type="primary" htmlType="submit" icon={<SearchOutlined />} loading={loading}>
                  搜索
                </Button>
                <Button icon={<ReloadOutlined />} onClick={handleReset}>
                  重置
                </Button>
              </Space>
            </Col>
          </Row>
        </Form>
      </Card>

      {/* 搜索结果 */}
      {total > 0 && (
        <div style={{ marginBottom: 12 }}>
          <Text type="secondary">共找到 <Text strong>{total}</Text> 条结果</Text>
        </div>
      )}

      <Spin spinning={loading}>
        {results.length === 0 && !loading ? (
          <Empty description="请输入搜索条件后点击搜索" />
        ) : (
          <>
            <List
              dataSource={results}
              renderItem={(item) => (
                <Card
                  style={{ marginBottom: 16 }}
                  hoverable
                  onClick={() => handleViewDetail(item.id)}
                >
                  <Space direction="vertical" size="small" style={{ width: '100%' }}>
                    <Title level={4} style={{ margin: 0, cursor: 'pointer', color: '#1677ff' }}>
                      <FileTextOutlined style={{ marginRight: 8 }} />
                      {item.title}
                    </Title>
                    <Space wrap>
                      {item.procurement_type && (
                        <Tag color={getTypeColor(item.procurement_type)}>{item.procurement_type}</Tag>
                      )}
                      {item.region && (
                        <Tag icon={<EnvironmentOutlined />}>{item.region}</Tag>
                      )}
                      {item.budget_amount && (
                        <Tag icon={<DollarOutlined />} color="red">
                          预算: {item.budget_amount}万元
                        </Tag>
                      )}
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
              locale={{ emptyText: '未找到符合条件的公告' }}
            />
            {total > PAGE_SIZE && (
              <div style={{ textAlign: 'center', marginTop: 16 }}>
                <Pagination
                  current={currentPage}
                  total={total}
                  pageSize={PAGE_SIZE}
                  onChange={handlePageChange}
                  showSizeChanger={false}
                  showTotal={(t) => `共 ${t} 条`}
                />
              </div>
            )}
          </>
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
                  {detailData.procurement_type ? (
                    <Tag color={getTypeColor(detailData.procurement_type)}>{detailData.procurement_type}</Tag>
                  ) : '—'}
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
              <Divider>公告正文</Divider>
              <Paragraph style={{ whiteSpace: 'pre-wrap', lineHeight: 1.8 }}>
                {detailData.content || '暂无正文内容'}
              </Paragraph>
            </div>
          ) : (
            !detailLoading && <Empty description="暂无详情数据" />
          )}
        </Spin>
      </Drawer>
    </div>
  );
}

export default SearchPage;
