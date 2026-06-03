import React, { useState, useEffect } from 'react';
import {
  Card, Button, Table, Tag, Space, Typography, Modal, Form,
  Input, Select, InputNumber, Switch, message, Tabs, Badge, Empty, Popconfirm
} from 'antd';
import {
  PlusOutlined, BellOutlined, DeleteOutlined, EditOutlined,
  CheckOutlined, FileTextOutlined
} from '@ant-design/icons';
import api from '../services/api';

const { Title, Text } = Typography;
const { Option } = Select;
const { TabPane } = Tabs;

const REGIONS = [
  '广州市', '深圳市', '珠海市', '汕头市', '佛山市', '韶关市',
  '河源市', '梅州市', '惠州市', '汕尾市', '东莞市', '中山市',
  '江门市', '阳江市', '湛江市', '茂名市', '肇庆市', '清远市',
  '潮州市', '揭州市', '云浮市',
];

function AlertPage() {
  const [rules, setRules] = useState([]);
  const [records, setRecords] = useState([]);
  const [rulesLoading, setRulesLoading] = useState(false);
  const [recordsLoading, setRecordsLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingRule, setEditingRule] = useState(null);
  const [unreadCount, setUnreadCount] = useState(0);
  const [form] = Form.useForm();

  useEffect(() => {
    fetchRules();
    fetchRecords();
  }, []);

  const fetchRules = async () => {
    setRulesLoading(true);
    try {
      const data = await api.get('/announcements/alert-rules/');
      setRules(data.results || data || []);
    } catch (e) {
      message.error('加载预警规则失败');
    } finally {
      setRulesLoading(false);
    }
  };

  const fetchRecords = async () => {
    setRecordsLoading(true);
    try {
      const data = await api.get('/announcements/alert-records/');
      const list = data.results || data || [];
      setRecords(list);
      setUnreadCount(list.filter(r => !r.is_read).length);
    } catch (e) {
      message.error('加载预警记录失败');
    } finally {
      setRecordsLoading(false);
    }
  };

  const handleSaveRule = async (values) => {
    try {
      const payload = {
        name: values.name,
        keywords: values.keywords ? values.keywords.split(/[,，\n]/).map(k => k.trim()).filter(Boolean) : [],
        regions: values.regions || [],
        procurement_types: values.procurement_types || [],
        min_budget: values.min_budget || null,
        max_budget: values.max_budget || null,
        is_active: values.is_active !== false,
      };
      if (editingRule) {
        await api.patch(`/announcements/alert-rules/${editingRule.id}/`, payload);
        message.success('规则更新成功');
      } else {
        await api.post('/announcements/alert-rules/', payload);
        message.success('规则创建成功');
      }
      setModalOpen(false);
      form.resetFields();
      setEditingRule(null);
      fetchRules();
    } catch (e) {
      message.error('保存失败');
    }
  };

  const handleDeleteRule = async (id) => {
    try {
      await api.delete(`/announcements/alert-rules/${id}/`);
      message.success('规则已删除');
      fetchRules();
    } catch (e) {
      message.error('删除失败');
    }
  };

  const handleToggleRule = async (rule) => {
    try {
      await api.patch(`/announcements/alert-rules/${rule.id}/`, { is_active: !rule.is_active });
      fetchRules();
    } catch (e) {
      message.error('操作失败');
    }
  };

  const handleEditRule = (rule) => {
    setEditingRule(rule);
    form.setFieldsValue({
      name: rule.name,
      keywords: (rule.keywords || []).join('，'),
      regions: rule.regions || [],
      procurement_types: rule.procurement_types || [],
      min_budget: rule.min_budget,
      max_budget: rule.max_budget,
      is_active: rule.is_active,
    });
    setModalOpen(true);
  };

  const handleMarkRead = async (id) => {
    try {
      await api.patch(`/announcements/alert-records/${id}/`, { is_read: true });
      fetchRecords();
    } catch (e) {}
  };

  const handleMarkAllRead = async () => {
    try {
      await api.post('/announcements/alert-records/mark-all-read/');
      message.success('已全部标记为已读');
      fetchRecords();
    } catch (e) {
      message.error('操作失败');
    }
  };

  const ruleColumns = [
    { title: '规则名称', dataIndex: 'name', key: 'name', render: t => <Text strong>{t}</Text> },
    {
      title: '关键词', dataIndex: 'keywords', key: 'keywords',
      render: (kws) => (kws || []).map(k => <Tag key={k} color="blue">{k}</Tag>)
    },
    {
      title: '采购类别', dataIndex: 'procurement_types', key: 'types',
      render: (types) => (types || []).map(t => <Tag key={t} color="green">{t}</Tag>)
    },
    {
      title: '预算范围', key: 'budget',
      render: (_, r) => r.min_budget || r.max_budget
        ? `${r.min_budget || 0}万 ~ ${r.max_budget || '不限'}万`
        : '不限'
    },
    { title: '触发次数', dataIndex: 'trigger_count', key: 'trigger_count', align: 'center' },
    {
      title: '状态', dataIndex: 'is_active', key: 'is_active', align: 'center',
      render: (active, record) => (
        <Switch checked={active} onChange={() => handleToggleRule(record)} size="small" />
      )
    },
    {
      title: '操作', key: 'action', align: 'center',
      render: (_, record) => (
        <Space>
          <Button size="small" icon={<EditOutlined />} onClick={() => handleEditRule(record)}>编辑</Button>
          <Popconfirm title="确认删除该规则？" onConfirm={() => handleDeleteRule(record.id)}>
            <Button size="small" danger icon={<DeleteOutlined />}>删除</Button>
          </Popconfirm>
        </Space>
      )
    }
  ];

  const recordColumns = [
    { title: '触发时间', dataIndex: 'created_at', key: 'created_at', width: 160 },
    { title: '匹配规则', key: 'rule', render: (_, r) => <Tag color="orange">{r.rule_name || r.rule?.name || '—'}</Tag> },
    {
      title: '公告标题', key: 'title',
      render: (_, r) => (
        <Text style={{ color: r.is_read ? '#999' : '#1677ff' }}>
          <FileTextOutlined style={{ marginRight: 6 }} />
          {r.announcement_title || r.announcement?.title || '—'}
        </Text>
      )
    },
    { title: '匹配原因', dataIndex: 'match_reason', key: 'reason', render: t => t || '关键词匹配' },
    {
      title: '状态', key: 'read', align: 'center',
      render: (_, r) => r.is_read
        ? <Tag>已读</Tag>
        : <Tag color="red">未读</Tag>
    },
    {
      title: '操作', key: 'action', align: 'center',
      render: (_, r) => !r.is_read && (
        <Button size="small" icon={<CheckOutlined />} onClick={() => handleMarkRead(r.id)}>标为已读</Button>
      )
    }
  ];

  return (
    <div>
      <Title level={2}>商机预警</Title>

      <Tabs defaultActiveKey="rules">
        <TabPane
          tab={<span><BellOutlined />预警规则</span>}
          key="rules"
        >
          <Card
            extra={
              <Button type="primary" icon={<PlusOutlined />} onClick={() => { setEditingRule(null); form.resetFields(); setModalOpen(true); }}>
                新建规则
              </Button>
            }
          >
            {rules.length === 0 && !rulesLoading ? (
              <Empty description="暂无预警规则，点击右上角新建" />
            ) : (
              <Table
                columns={ruleColumns}
                dataSource={rules}
                rowKey="id"
                loading={rulesLoading}
                pagination={{ pageSize: 10 }}
              />
            )}
          </Card>
        </TabPane>

        <TabPane
          tab={
            <span>
              <Badge count={unreadCount} size="small" offset={[4, -2]}>
                预警记录
              </Badge>
            </span>
          }
          key="records"
        >
          <Card
            extra={unreadCount > 0 && (
              <Button onClick={handleMarkAllRead}>全部标为已读</Button>
            )}
          >
            {records.length === 0 && !recordsLoading ? (
              <Empty description="暂无预警记录" />
            ) : (
              <Table
                columns={recordColumns}
                dataSource={records}
                rowKey="id"
                loading={recordsLoading}
                pagination={{ pageSize: 10 }}
              />
            )}
          </Card>
        </TabPane>
      </Tabs>

      {/* 新建/编辑规则弹窗 */}
      <Modal
        title={editingRule ? '编辑预警规则' : '新建预警规则'}
        open={modalOpen}
        onCancel={() => { setModalOpen(false); setEditingRule(null); form.resetFields(); }}
        onOk={() => form.submit()}
        width={600}
        okText="保存"
        cancelText="取消"
      >
        <Form form={form} layout="vertical" onFinish={handleSaveRule}>
          <Form.Item name="name" label="规则名称" rules={[{ required: true, message: '请输入规则名称' }]}>
            <Input placeholder="如：软件开发项目" />
          </Form.Item>
          <Form.Item name="keywords" label="关键词（多个用逗号分隔）" rules={[{ required: true, message: '请输入至少一个关键词' }]}>
            <Input.TextArea rows={2} placeholder="如：软件开发，系统建设，信息化" />
          </Form.Item>
          <Form.Item name="regions" label="关注地区（可多选，不选表示全部）">
            <Select mode="multiple" placeholder="选择关注地区" allowClear>
              {REGIONS.map(r => <Option key={r} value={r}>{r}</Option>)}
            </Select>
          </Form.Item>
          <Form.Item name="procurement_types" label="采购类别（可多选，不选表示全部）">
            <Select mode="multiple" placeholder="选择采购类别" allowClear>
              <Option value="货物">货物</Option>
              <Option value="服务">服务</Option>
              <Option value="工程">工程</Option>
            </Select>
          </Form.Item>
          <Form.Item label="预算范围（万元）">
            <Space>
              <Form.Item name="min_budget" noStyle>
                <InputNumber placeholder="最小值" min={0} style={{ width: 140 }} />
              </Form.Item>
              <Text type="secondary">至</Text>
              <Form.Item name="max_budget" noStyle>
                <InputNumber placeholder="最大值" min={0} style={{ width: 140 }} />
              </Form.Item>
            </Space>
          </Form.Item>
          <Form.Item name="is_active" label="立即启用" valuePropName="checked" initialValue={true}>
            <Switch />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}

export default AlertPage;
