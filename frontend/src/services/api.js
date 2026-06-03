/**
 * API服务 - 统一管理所有后端接口调用
 */

import axios from 'axios';
import { message } from 'antd';

// 创建axios实例
const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    const csrfToken = document.cookie
      .split('; ')
      .find(row => row.startsWith('csrftoken='))
      ?.split('=')[1];
    if (csrfToken) {
      config.headers['X-CSRFToken'] = csrfToken;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    // 统一错误处理
    const errorMessage = error.response?.data?.error || '请求失败，请稍后重试';
    message.error(errorMessage);
    return Promise.reject(error);
  }
);

// ==================== 公告相关API ====================

/**
 * 获取公告列表
 */
export const getAnnouncements = (params) => {
  return api.get('/announcements/', { params });
};

/**
 * 获取公告详情
 */
export const getAnnouncementDetail = (id) => {
  return api.get(`/announcements/${id}/`);
};

/**
 * 搜索公告
 */
export const searchAnnouncements = (data) => {
  return api.post('/announcements/search/', data);
};

/**
 * 获取统计数据
 */
export const getStatistics = () => {
  return api.get('/announcements/statistics/');
};

/**
 * 获取热门公告
 */
export const getHotAnnouncements = (limit = 10) => {
  return api.get('/announcements/hot_announcements/', { params: { limit } });
};

/**
 * 获取最新公告
 */
export const getLatestAnnouncements = (limit = 10) => {
  return api.get('/announcements/latest_announcements/', { params: { limit } });
};

/**
 * 获取高价值公告
 */
export const getHighValueAnnouncements = (limit = 10) => {
  return api.get('/announcements/high_value_announcements/', { params: { limit } });
};

// ==================== 用户相关API ====================

/**
 * 用户注册
 */
export const register = (data) => {
  return api.post('/users/register/', data);
};

/**
 * 用户登录
 */
export const login = (data) => {
  return api.post('/users/login/', data);
};

/**
 * 用户登出
 */
export const logout = () => {
  return api.post('/users/logout/');
};

/**
 * 获取用户信息
 */
export const getUserProfile = () => {
  return api.get('/users/profile/');
};

/**
 * 更新用户信息
 */
export const updateUserProfile = (data) => {
  return api.put('/users/update_profile/', data);
};

// ==================== 爬虫相关API ====================

/**
 * 启动爬虫任务
 */
export const startCrawl = (data) => {
  return api.post('/crawler/start_crawl/', data);
};

/**
 * 获取爬虫任务列表
 */
export const getCrawlTasks = (params) => {
  return api.get('/crawler/tasks/', { params });
};

/**
 * 获取爬虫统计
 */
export const getCrawlerStatistics = () => {
  return api.get('/crawler/statistics/');
};

export default api;
