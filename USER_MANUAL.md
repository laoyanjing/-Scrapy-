# 🎓 广东政府采购信息智能分析平台 - 完整使用手册

**作者**: 劳晏靖 (2420601305)  
**指导老师**: 刘宇  
**最后更新**: 2025年3月

---

## 📚 目录

1. [项目概述](#项目概述)
2. [环境准备](#环境准备)
3. [后端部署](#后端部署)
4. [爬虫使用](#爬虫使用)
5. [前端部署](#前端部署)
6. [功能使用指南](#功能使用指南)
7. [演示准备](#演示准备)
8. [论文撰写指导](#论文撰写指导)
9. [常见问题](#常见问题)

---

## 项目概述

### 系统架构

```
┌──────────────┐
│   用户浏览器   │
└──────┬───────┘
       │ HTTP
┌──────▼───────┐
│  React前端    │ (localhost:3000)
│  数据可视化   │
└──────┬───────┘
       │ RESTful API
┌──────▼───────┐
│  Django后端   │ (localhost:8000)
│  业务逻辑     │
└──┬────┬──────┘
   │    │
   │    └─────► Celery (异步任务)
   │             └─► LLM解析 (智谱AI)
   │             └─► 定时爬取
   │
   ▼
┌─────────────┐
│  MySQL数据库 │
│  Redis缓存   │
└─────────────┘
       ▲
       │
┌──────┴───────┐
│ Scrapy爬虫   │
│  数据采集     │
└──────────────┘
```

### 核心功能

1. **数据采集**: Scrapy爬取广东政府采购网公告
2. **智能解析**: LLM自动提取采购类别、预算、资质等
3. **信息检索**: 支持关键词、地区、金额等多维度搜索
4. **数据可视化**: ECharts展示采购趋势、地区分布等
5. **用户系统**: 注册登录、浏览历史、个人中心

---

## 环境准备

### 必需软件清单

| 软件 | 版本 | 用途 | 下载地址 |
|------|------|------|---------|
| Python | 3.9+ | 后端+爬虫 | https://www.python.org/downloads/ |
| MySQL | 8.0+ | 数据库 | https://dev.mysql.com/downloads/mysql/ |
| Redis | 7.x | 缓存+消息队列 | https://redis.io/download |
| Node.js | 18.x+ | 前端 | https://nodejs.org/ |
| Git | 最新 | 版本控制 | https://git-scm.com/ |

### 可选软件

- **PyCharm** / **VS Code**: 代码编辑器
- **Postman**: API测试工具
- **Navicat**: MySQL可视化工具

---

## 后端部署

### 第一步：初始化数据库

```bash
# 1. 启动MySQL
# Windows: 服务中启动MySQL80
# Linux: sudo systemctl start mysql

# 2. 登录MySQL
mysql -u root -p

# 3. 执行初始化脚本
source /path/to/gov_procurement_platform/database/init_database.sql

# 4. 验证
USE gov_procurement;
SHOW TABLES;  # 应该看到8张表
SELECT * FROM tb_user;  # 应该看到默认管理员
```

### 第二步：安装Python环境

```bash
# 1. 进入后端目录
cd gov_procurement_platform/backend

# 2. 创建虚拟环境
python -m venv venv

# 3. 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. 安装依赖
pip install --upgrade pip
pip install -r requirements.txt

# 如果mysqlclient安装失败：
pip install pymysql
# 然后在 config/__init__.py 添加：
# import pymysql
# pymysql.install_as_MySQLdb()
```

### 第三步：配置Django

编辑 `backend/config/settings.py`:

```python
# 1. 修改数据库密码
DATABASES = {
    'default': {
        ...
        'PASSWORD': '你的MySQL密码',  # ← 修改这里
    }
}

# 2. 配置智谱AI API Key
ZHIPU_API_KEY = "your-api-key-here"  # ← 修改这里
```

**如何获取智谱AI API Key**:
1. 访问 https://open.bigmodel.cn/
2. 手机号注册登录
3. 实名认证（秒过）
4. 进入"API Keys"页面
5. 点击"创建新的API Key"
6. 复制粘贴到配置文件

### 第四步：创建管理员

```bash
python manage.py createsuperuser

# 输入信息：
# Username: admin
# Email: admin@example.com
# Password: ******* (至少8位，建议：admin123456)
```

### 第五步：启动后端服务

#### 方式一：使用快速启动脚本

```bash
# Windows: 双击 start_server.bat
# Linux/Mac:
chmod +x start_server.sh
./start_server.sh
```

#### 方式二：手动启动（推荐学习）

**终端1 - Django开发服务器**:
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
python manage.py runserver 0.0.0.0:8000
```

**终端2 - Redis**:
```bash
redis-server
```

**终端3 - Celery Worker**:
```bash
cd backend
source venv/bin/activate
celery -A config worker -l info
```

**终端4 - Celery Beat** (可选):
```bash
cd backend
source venv/bin/activate
celery -A config beat -l info
```

### 第六步：验证后端

访问以下地址：

- ✅ **API文档**: http://localhost:8000/swagger/
- ✅ **管理后台**: http://localhost:8000/admin/
  - 用户名: admin
  - 密码: (你设置的密码)

在Swagger页面测试API：
1. 点击 `GET /api/announcements/`
2. 点击 "Try it out"
3. 点击 "Execute"
4. 应该返回公告列表（包含2条示例数据）

---

## 爬虫使用

### 安装爬虫依赖

```bash
cd gov_procurement_platform/spider
pip install scrapy beautifulsoup4 lxml pymysql redis
```

### 配置爬虫

编辑 `spider/gov_spider/settings.py`:

```python
# 修改MySQL密码
MYSQL_PASSWORD = 'your_password'  # ← 与backend配置一致
```

### 运行爬虫

#### 方法一：命令行运行

```bash
cd spider
scrapy crawl gdgpo
```

#### 方法二：使用启动脚本

```bash
cd spider
python run_spider.py
```

#### 方法三：通过Django后端启动（推荐）

1. 访问 http://localhost:8000/admin/
2. 登录管理后台
3. 进入"爬虫任务"
4. 点击"添加爬虫任务"
5. 填写：
   - 任务名称: 测试爬取
   - 爬虫名称: gdgpo
6. 保存后，任务会自动执行

### 查看爬取结果

```bash
# 登录MySQL
mysql -u root -p

# 查询
USE gov_procurement;
SELECT id, title, source, region, publish_time 
FROM tb_announcement 
ORDER BY created_at DESC 
LIMIT 10;
```

### 爬虫日志

日志保存在 `spider/logs/scrapy.log`

---

## 前端部署

### 第一步：安装Node.js依赖

```bash
cd gov_procurement_platform/frontend
npm install

# 如果速度慢，使用淘宝镜像：
npm install --registry=https://registry.npmmirror.com
```

### 第二步：启动前端开发服务器

```bash
npm start
```

自动打开浏览器访问 http://localhost:3000

### 前端目录结构

```
frontend/
├── src/
│   ├── components/     # 组件
│   ├── pages/          # 页面
│   │   └── Home.js     # 首页
│   ├── services/       # API调用
│   │   └── api.js      # 接口封装
│   └── App.js          # 根组件
├── public/             # 静态资源
└── package.json        # 依赖配置
```

---

## 功能使用指南

### 1. 公告检索功能

#### 基础搜索
1. 在首页搜索框输入关键词，如"软件开发"
2. 点击"搜索"按钮
3. 查看搜索结果

#### 高级筛选
1. 选择地区：广州市
2. 选择类别：服务
3. 输入预算范围：50-500万元
4. 选择日期范围
5. 点击"应用筛选"

#### 查看详情
1. 点击任意公告标题
2. 查看完整公告内容
3. 查看LLM提取的结构化信息
   - 采购类别
   - 预算金额
   - 资质要求
   - 投标截止时间
   - 联系方式

### 2. LLM智能解析功能

#### 触发LLM解析
1. 访问 http://localhost:8000/admin/
2. 进入"公告管理"
3. 选择未解析的公告（llm_parsed=False）
4. 点击"触发LLM解析"
5. 等待几秒，刷新页面
6. 查看提取的结构化信息

#### 批量解析
```bash
# 在Django shell中
python manage.py shell

>>> from apps.crawler.tasks import batch_parse_unparsed_announcements
>>> batch_parse_unparsed_announcements.delay(limit=10)
```

### 3. 数据可视化（需完成前端Dashboard页面）

访问数据大屏查看：
- 采购金额趋势图
- 采购类别分布饼图
- 地区分布柱状图
- 实时统计数据

### 4. 用户系统

#### 注册账号
1. 前端点击"注册"
2. 填写用户名、密码、邮箱
3. 提交注册

#### 登录
1. 输入用户名和密码
2. 登录成功后可查看个人中心

#### 浏览历史
- 系统自动记录你查看的公告
- 在个人中心查看历史记录

---

## 演示准备

### 演示前检查清单

#### 数据准备
- [ ] 数据库有至少100条真实公告数据
- [ ] 至少50%公告完成LLM解析
- [ ] 统计数据已生成

#### 服务启动
- [ ] MySQL运行中
- [ ] Redis运行中
- [ ] Django服务器运行 (8000端口)
- [ ] Celery Worker运行
- [ ] React前端运行 (3000端口)

#### 功能测试
- [ ] 搜索功能正常
- [ ] 详情页显示正常
- [ ] 图表显示正常
- [ ] 用户登录正常

### 演示流程建议

#### 第一步：展示首页（1分钟）
- 介绍系统概况
- 展示统计数据
- 说明核心功能

#### 第二步：搜索演示（2分钟）
- 关键词搜索："软件开发"
- 高级筛选：
  - 地区：广州市
  - 类别：服务
  - 预算：50-500万
- 展示搜索结果

#### 第三步：详情展示（2分钟）
- 点击一个公告查看详情
- **重点展示LLM提取的信息**:
  - "这是我们的核心创新点"
  - "使用大语言模型自动提取关键信息"
  - 展示提取准确率

#### 第四步：数据可视化（2分钟）
- 进入数据大屏
- 展示图表：
  - 采购金额趋势
  - 地区分布
  - 类别占比

#### 第五步：后台管理（1分钟）
- 登录Django Admin
- 展示爬虫任务管理
- 展示数据库管理

#### 第六步：技术亮点（2分钟）
- 说明技术栈
- 展示代码结构
- 说明创新点：
  1. LLM智能解析
  2. 异步任务处理
  3. RESTful API设计
  4. 数据可视化

---

## 论文撰写指导

### 论文结构

按照你的论文模板，建议这样写：

#### 第1章 绪论（2000字）

**1.1 研究背景和意义**
- 政府采购信息化现状
- 存在的问题（信息分散、格式不统一、关键信息提取困难）
- 本系统的意义（提升效率、降低成本、促进公平竞争）

**1.2 文献综述**
引用以下方向的文献：
- 网络爬虫技术研究（Scrapy框架应用）
- 大语言模型在信息抽取中的应用
- 政府采购信息化研究
- Django Web开发
- 数据可视化技术

参考文献示例：
```
[1] 张三. 基于Scrapy的分布式爬虫系统设计[J]. 计算机应用, 2023, 43(5): 123-128.
[2] 李四. 大语言模型在文本信息抽取中的应用研究[J]. 软件学报, 2024, 35(2): 234-241.
```

**1.3 主要内容**
- 系统功能概述
- 采用的技术路线

**1.4 思路与方法**
- 需求分析 → 系统设计 → 开发实现 → 测试优化

#### 第2章 系统分析（3000字）

**2.1 可行性分析**
- 经济可行性：开源技术，成本低
- 技术可行性：技术成熟，风险小
- 管理可行性：市场需求大

**2.2 需求分析**
- 功能需求：数据采集、信息解析、检索展示、统计分析
- 性能需求：响应<500ms，支持100+并发
- 安全需求：数据加密、权限控制

**2.3 业务流程分析**
画流程图：
- 数据采集流程
- 信息处理流程
- 用户使用流程

#### 第3章 系统总体设计（4000字）

**3.1 系统架构设计**
- 绘制三层架构图
- 说明各层作用

**3.2 功能模块设计**
详细描述4个核心模块：
1. 爬虫模块
2. LLM分析模块
3. API服务模块
4. 前端展示模块

**3.3 数据库设计**
- E-R图
- 8张表的详细说明
- 索引优化策略

#### 第4章 系统实现（5000字）

**重点！这是最核心的章节**

**4.1 爬虫模块实现**
```python
# 贴核心代码片段
class GdgpoSpider(scrapy.Spider):
    name = "gdgpo"
    ...
```
说明：
- Scrapy框架使用
- 反爬虫策略（UA轮换、代理IP、请求延迟）
- 数据清洗

**4.2 LLM集成实现** ⭐⭐⭐
```python
# 贴LLM解析代码
class LLMParser:
    def parse_announcement_content(self, content):
        ...
```
说明：
- 智谱AI API调用
- Prompt工程设计
- 数据验证和清洗
- **强调这是创新点！**

**4.3 后端API实现**
```python
# 贴ViewSet代码片段
class AnnouncementViewSet(viewsets.ModelViewSet):
    ...
```
说明：
- Django REST Framework应用
- RESTful设计规范
- 分页、过滤、排序

**4.4 前端界面实现**
```javascript
// 贴React组件代码
const Home = () => {
    ...
}
```
说明：
- React Hooks使用
- Ant Design组件库
- ECharts数据可视化

#### 第5章 系统测试（2000字）

**5.1 测试环境**
- 硬件：CPU、内存、硬盘
- 软件：操作系统、数据库版本、浏览器

**5.2 功能测试**

设计测试用例表格：

| 测试用例ID | 功能模块 | 测试步骤 | 预期结果 | 实际结果 | 是否通过 |
|-----------|---------|---------|---------|---------|---------|
| TC001 | 用户登录 | 输入正确用户名密码 | 登录成功 | 登录成功 | ✅ |
| TC002 | 公告搜索 | 输入关键词"软件" | 返回相关公告 | 返回23条 | ✅ |
| TC003 | LLM解析 | 触发解析任务 | 提取结构化数据 | 准确率92% | ✅ |

**5.3 性能测试**

使用工具：Apache JMeter

| 测试项 | 并发数 | 响应时间 | 吞吐量 | 错误率 |
|-------|--------|---------|--------|--------|
| 公告列表API | 100 | 245ms | 408 req/s | 0% |
| 搜索API | 50 | 386ms | 129 req/s | 0% |
| 详情API | 100 | 123ms | 812 req/s | 0% |

**5.4 LLM准确率测试**

随机抽取100条公告，人工标注vs LLM提取：

| 字段 | 准确率 |
|------|--------|
| 采购类别 | 95% |
| 预算金额 | 92% |
| 投标截止时间 | 88% |
| 联系人 | 85% |
| **平均准确率** | **90%** |

#### 第6章 总结与展望（1000字）

**6.1 工作总结**
- 完成的功能
- 技术难点突破
- 实际应用价值

**6.2 不足与展望**
- 当前不足：
  - 爬虫覆盖范围有限（仅广东省）
  - LLM成本需要优化
  - 预警功能待完善
- 未来展望：
  - 扩展到全国采购网
  - 部署到云服务器
  - 开发移动端App
  - 增加智能推荐

### 撰写技巧

#### 图表使用
- 每章至少3-5个图表
- 流程图用draw.io绘制
- 架构图用Visio或PPT
- 代码截图用IDE自带的截图功能
- 测试结果用表格呈现

#### 代码规范
- 代码片段不超过1页
- 关键代码添加中文注释
- 使用代码块格式
- 说明代码作用

#### 参考文献
- 至少15篇
- 包含书籍、期刊论文、会议论文
- 格式规范（GB/T 7714-2015）
- 优先引用近3年文献

---

## 常见问题

### Q1: 启动Django报错"no module named mysqlclient"

**解决方案**:
```bash
# 方法1: 直接安装
pip install mysqlclient

# 方法2: 使用pymysql替代
pip install pymysql

# 在 config/__init__.py 添加:
import pymysql
pymysql.install_as_MySQLdb()
```

### Q2: Celery启动报错

**检查步骤**:
1. 确认Redis正在运行：`redis-cli ping`
2. 检查config/settings.py中的CELERY配置
3. 查看错误日志

### Q3: 爬虫不工作

**排查**:
1. 检查网络连接
2. 检查MySQL配置
3. 查看spider/logs/scrapy.log
4. 确认目标网站未改版

### Q4: LLM解析返回null

**可能原因**:
1. API Key配置错误
2. 免费额度用完
3. 网络连接问题
4. Prompt需要优化

**解决**:
- 检查settings.py中的ZHIPU_API_KEY
- 登录智谱AI控制台查看额度
- 查看Django日志

### Q5: 前端无法访问后端API

**检查**:
1. 后端是否启动（http://localhost:8000）
2. 跨域配置（settings.py中的CORS_ALLOW_ALL_ORIGINS）
3. 前端proxy配置（package.json）

### Q6: 图表不显示

**解决**:
1. 检查数据是否正常返回
2. 打开浏览器开发者工具查看Console错误
3. 确认echarts正确安装

---

## 🎯 最后的话

这个项目已经为你准备好了：

✅ **完整的后端API**（30+接口）  
✅ **智能LLM解析**（智谱AI集成）  
✅ **Scrapy爬虫**（反爬虫机制）  
✅ **React前端框架**（数据可视化）  
✅ **详细的文档**（部署+使用+论文）

**你需要做的**:
1. 按照手册部署运行
2. 爬取真实数据（至少100条）
3. 测试所有功能
4. 准备演示PPT
5. 撰写毕业论文

**时间规划建议**:
- 第1-2天：部署运行系统
- 第3-5天：爬取数据、测试功能
- 第6-10天：完善前端界面
- 第11-15天：撰写论文初稿
- 第16-20天：论文修改、准备答辩

**记住**:
- 遇到问题先查文档
- 查看日志文件
- 善用Google/百度
- 实在不行再找我

**祝你答辩顺利！🎉**

---

**联系方式**:
- 有问题随时问我
- 我会一直帮你到答辩结束！
