# 广东政府采购信息智能分析平台

**作者**: 劳晏靖 (2420601305)  
**指导老师**: 刘宇  
**学校**: 广外南国商学院 计算机科学与技术专业

---

## 🎯 项目简介

本项目是一个基于Scrapy、Django和React的政府采购信息智能分析平台，使用大语言模型(LLM)实现智能信息提取，为投标人员提供一站式信息服务。

### 核心特性

- ✅ **智能化**: 集成智谱AI大语言模型自动提取关键信息
- ✅ **全栈开发**: Django后端 + React前端 + Scrapy爬虫
- ✅ **异步处理**: Celery处理耗时任务，响应迅速
- ✅ **数据可视化**: ECharts图表展示采购趋势
- ✅ **RESTful API**: 30+标准化API接口

---

## 🚀 快速开始

**第一步**: 阅读 `USER_MANUAL.md` - 这是最重要的文档！⭐⭐⭐

**第二步**: 按照手册部署系统

**第三步**: 测试功能，准备演示

---

## 📚 重要文档

| 文档 | 说明 | 重要性 |
|------|------|--------|
| **USER_MANUAL.md** | 完整使用手册（部署+使用+论文指导） | ⭐⭐⭐⭐⭐ |
| **DEPLOYMENT_GUIDE.md** | 详细部署指南 | ⭐⭐⭐⭐ |
| **PROJECT_STATUS.md** | 项目进度报告 | ⭐⭐⭐ |
| **technical_roadmap.md** | 技术方案 | ⭐⭐⭐ |

---

## 📁 项目结构

```
gov_procurement_platform/
├── 📄 USER_MANUAL.md         ← 先读这个！
├── 📄 DEPLOYMENT_GUIDE.md
├── 📄 PROJECT_STATUS.md
├── 🚀 start_server.sh/bat
├── 💾 database/              # MySQL建表脚本
├── 🐍 backend/               # Django后端（已完成）
├── 🕷️ spider/                # Scrapy爬虫（已完成）
└── ⚛️ frontend/              # React前端（框架已搭建）
```

---

## ✅ 已完成功能

### 后端API（100%）
- ✅ 30+ RESTful接口
- ✅ 用户认证系统
- ✅ 公告CRUD
- ✅ 高级搜索
- ✅ 统计分析
- ✅ Swagger文档

### LLM集成（100%）
- ✅ 智谱AI调用
- ✅ Prompt工程
- ✅ 数据验证
- ✅ 异步解析

### 爬虫（100%）
- ✅ Scrapy框架
- ✅ 反爬虫机制
- ✅ 数据清洗
- ✅ MySQL存储

### 前端（50%）
- ✅ 项目框架
- ✅ API封装
- ✅ 首页组件
- ⏳ 详情页
- ⏳ 数据大屏

---

## 🎓 毕设答辩准备

### 演示准备
1. 爬取100+条真实数据
2. 测试所有功能
3. 制作PPT（15页）
4. 准备演示流程

### 论文撰写
- 参考 `USER_MANUAL.md` 第8章
- 6个章节约15000字
- 至少15篇参考文献

### 创新点
1. **LLM智能解析** ⭐
2. **异步任务处理**
3. **RESTful设计**
4. **数据可视化**

---

## ⚠️ 重要提醒

### 必须配置
1. MySQL密码（settings.py）
2. 智谱API Key（settings.py）
   - 注册：https://open.bigmodel.cn/
   - 免费2500万tokens

### 必须运行
1. MySQL服务
2. Redis服务
3. Django服务器
4. Celery Worker

---

## 📞 遇到问题？

1. 先查 `USER_MANUAL.md` 第9章（常见问题）
2. 查看日志文件
3. Google/百度搜索错误信息
4. 实在不行再问我

---

**祝你答辩顺利！🎉**
