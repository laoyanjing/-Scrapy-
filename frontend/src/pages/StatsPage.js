import React, { useState, useEffect } from 'react';
import {
  Card, Row, Col, Typography, Spin, Statistic, Select, Empty, message
} from 'antd';
import {
  FileTextOutlined, DollarOutlined, RiseOutlined, ThunderboltOutlined
} from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';
import { getStatistics } from '../services/api';

const { Title, Text } = Typography;
const { Option } = Select;

function StatsPage() {
  const [loading, setLoading] = useState(false);
  const [statsData, setStatsData] = useState(null);
  const [timeRange, setTimeRange] = useState('30');

  useEffect(() => {
    fetchStats();
  }, [timeRange]);

  const fetchStats = async () => {
    setLoading(true);
    try {
      const data = await getStatistics({ days: timeRange });
      setStatsData(data);
    } catch (e) {
      message.error('加载统计数据失败');
    } finally {
      setLoading(false);
    }
  };

  // 采购类别分布饼图
  const getPieOption = () => {
    // 后端字段是 type_distribution，每项有 procurement_type 和 count
    const raw = statsData?.type_distribution || [];
    const categoryData = raw
      .filter(d => d.procurement_type) // 过滤掉空类型
      .map(d => ({ name: d.procurement_type, value: d.count }));
    return {
      tooltip: { trigger: 'item', formatter: '{b}: {c}条 ({d}%)' },
      legend: { bottom: 0, left: 'center' },
      series: [{
        name: '采购类别',
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        label: { show: true, formatter: '{b}\n{d}%' },
        data: categoryData,
        color: ['#1677ff', '#52c41a', '#fa8c16'],
        emphasis: {
          itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0,0,0,0.3)' }
        }
      }]
    };
  };

  // 地区分布柱状图
  const getBarOption = () => {
    const regionData = statsData?.region_distribution || [];
    const regions = regionData.map(d => d.name || d.region || '');
    const counts = regionData.map(d => d.count || d.value || 0);
    return {
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
      xAxis: {
        type: 'category',
        data: regions,
        axisLabel: { rotate: 30, fontSize: 11 }
      },
      yAxis: { type: 'value', name: '公告数量（条）' },
      series: [{
        name: '公告数量',
        type: 'bar',
        data: counts,
        itemStyle: { color: '#1677ff', borderRadius: [4, 4, 0, 0] },
        emphasis: { itemStyle: { color: '#4096ff' } },
        label: { show: true, position: 'top', fontSize: 11 }
      }]
    };
  };

  // 预算区间分布图
  const getBudgetOption = () => {
    const budgetData = statsData?.budget_distribution || [
      { range: '0-50万', count: 0 },
      { range: '50-100万', count: 0 },
      { range: '100-500万', count: 0 },
      { range: '500-1000万', count: 0 },
      { range: '1000万以上', count: 0 },
    ];
    const ranges = budgetData.map(d => d.range || d.name || '');
    const counts = budgetData.map(d => d.count || d.value || 0);
    return {
      tooltip: { trigger: 'axis' },
      grid: { left: '3%', right: '4%', bottom: '8%', containLabel: true },
      xAxis: { type: 'category', data: ranges },
      yAxis: { type: 'value', name: '数量（条）' },
      series: [{
        name: '公告数量',
        type: 'bar',
        data: counts,
        itemStyle: {
          color: (params) => {
            const colors = ['#95de64', '#52c41a', '#1677ff', '#fa8c16', '#f5222d'];
            return colors[params.dataIndex % colors.length];
          },
          borderRadius: [4, 4, 0, 0]
        },
        label: { show: true, position: 'top' }
      }]
    };
  };

  // 每日新增趋势折线图
  const getTrendOption = () => {
    const trendData = statsData?.daily_trend || [];
    const dates = trendData.map(d => d.date || '');
    const counts = trendData.map(d => d.count || 0);
    return {
      tooltip: { trigger: 'axis' },
      grid: { left: '3%', right: '4%', bottom: '8%', containLabel: true },
      xAxis: {
        type: 'category',
        data: dates,
        axisLabel: { rotate: 30, fontSize: 10 }
      },
      yAxis: { type: 'value', name: '新增数量（条）' },
      series: [{
        name: '每日新增',
        type: 'line',
        data: counts,
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        lineStyle: { color: '#1677ff', width: 2 },
        itemStyle: { color: '#1677ff' },
        areaStyle: {
          color: {
            type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(22,119,255,0.3)' },
              { offset: 1, color: 'rgba(22,119,255,0.02)' }
            ]
          }
        }
      }]
    };
  };

  // 后端直接在根层级返回统计字段
  const summary = statsData || {};

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <Title level={2} style={{ margin: 0 }}>数据分析</Title>
        <Select value={timeRange} onChange={setTimeRange} style={{ width: 150 }}>
          <Option value="7">最近7天</Option>
          <Option value="30">最近30天</Option>
          <Option value="90">最近90天</Option>
        </Select>
      </div>

      <Spin spinning={loading}>
        {/* 顶部统计卡片 */}
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title="公告总数"
                value={summary.total_count || 0}
                suffix="条"
                prefix={<FileTextOutlined style={{ color: '#1677ff' }} />}
                valueStyle={{ color: '#1677ff' }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title="总预算金额"
                value={summary.total_budget ? Number(summary.total_budget).toFixed(0) : 0}
                suffix="万元"
                prefix={<DollarOutlined style={{ color: '#52c41a' }} />}
                valueStyle={{ color: '#52c41a' }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title="平均预算金额"
                value={summary.avg_budget ? Number(summary.avg_budget).toFixed(1) : 0}
                suffix="万元"
                prefix={<RiseOutlined style={{ color: '#fa8c16' }} />}
                valueStyle={{ color: '#fa8c16' }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Card>
              <Statistic
                title="今日新增"
                value={summary.today_count || 0}
                suffix="条"
                prefix={<ThunderboltOutlined style={{ color: '#f5222d' }} />}
                valueStyle={{ color: '#f5222d' }}
              />
            </Card>
          </Col>
        </Row>

        {/* 图表区域 */}
        {!statsData ? (
          <Empty description={<Text type="secondary">暂无统计数据，请确认数据库中已有公告数据</Text>} />
        ) : (
          <>
            <Row gutter={16} style={{ marginBottom: 24 }}>
              <Col xs={24} md={10}>
                <Card title="采购类别分布" style={{ height: 380 }}>
                  <ReactECharts
                    option={getPieOption()}
                    style={{ height: 300 }}
                    notMerge={true}
                  />
                </Card>
              </Col>
              <Col xs={24} md={14}>
                <Card title="地区分布统计（Top城市）" style={{ height: 380 }}>
                  <ReactECharts
                    option={getBarOption()}
                    style={{ height: 300 }}
                    notMerge={true}
                  />
                </Card>
              </Col>
            </Row>

            <Row gutter={16}>
              <Col xs={24} md={10}>
                <Card title="预算金额区间分布">
                  <ReactECharts
                    option={getBudgetOption()}
                    style={{ height: 300 }}
                    notMerge={true}
                  />
                </Card>
              </Col>
              <Col xs={24} md={14}>
                <Card title={`每日新增趋势（近${timeRange}天）`}>
                  <ReactECharts
                    option={getTrendOption()}
                    style={{ height: 300 }}
                    notMerge={true}
                  />
                </Card>
              </Col>
            </Row>
          </>
        )}
      </Spin>
    </div>
  );
}

export default StatsPage;
