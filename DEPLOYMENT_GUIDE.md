# 环境配置与部署指南

## 📋 系统要求

- **操作系统**: Windows 10/11, macOS, Linux (Ubuntu 20.04+)
- **Python**: 3.9 或更高版本
- **MySQL**: 8.0 或更高版本
- **Redis**: 7.x
- **Node.js**: 18.x 或更高版本 (前端需要)

---

## 🚀 第一步：数据库初始化

### 1. 安装MySQL 8.0

**Windows:**
```bash
# 下载并安装MySQL
# https://dev.mysql.com/downloads/mysql/
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install mysql-server
sudo mysql_secure_installation
```

**macOS:**
```bash
brew install mysql
brew services start mysql
```

### 2. 创建数据库

```bash
# 登录MySQL
mysql -u root -p

# 执行初始化脚本
source /path/to/gov_procurement_platform/database/init_database.sql

# 或者在MySQL命令行中
USE gov_procurement;
SHOW TABLES;  # 应该看到8张表
```

### 3. 创建数据库用户（推荐）

```sql
CREATE USER 'procurement_user'@'localhost' IDENTIFIED BY 'your_strong_password';
GRANT ALL PRIVILEGES ON gov_procurement.* TO 'procurement_user'@'localhost';
FLUSH PRIVILEGES;
```

---

## 🐍 第二步：Python环境配置

### 1. 安装Python 3.9+

**Windows:**
- 下载: https://www.python.org/downloads/
- 安装时勾选"Add Python to PATH"

**Ubuntu/Debian:**
```bash
sudo apt install python3.9 python3.9-venv python3-pip
```

**macOS:**
```bash
brew install python@3.9
```

### 2. 创建虚拟环境

```bash
cd gov_procurement_platform/backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### 3. 安装Python依赖

```bash
# 确保虚拟环境已激活
pip install --upgrade pip

# 安装所有依赖
pip install -r requirements.txt
```

### 常见问题：

**Q: mysqlclient安装失败？**
```bash
# Windows: 需要安装Microsoft C++ Build Tools
# 下载: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# 或者使用pymysql替代
pip install pymysql
# 然后在 config/__init__.py 添加:
import pymysql
pymysql.install_as_MySQLdb()
```

**Q: ddddocr安装失败？**
```bash
# 需要先安装pillow的依赖
pip install pillow
pip install ddddocr
```

---

## 🔧 第三步：配置Django

### 1. 修改配置文件

编辑 `backend/config/settings.py`：

```python
# 数据库配置
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'gov_procurement',
        'USER': 'procurement_user',  # 修改为你的用户名
        'PASSWORD': 'your_strong_password',  # 修改为你的密码
        'HOST': 'localhost',
        'PORT': '3306',
    }
}

# 智谱AI配置（注册后获取）
ZHIPU_API_KEY = "your-zhipu-api-key-here"
```

### 2. 创建管理员账号

```bash
python manage.py createsuperuser

# 按提示输入：
# Username: admin
# Email: admin@example.com
# Password: （设置强密码）
```

### 3. 收集静态文件

```bash
python manage.py collectstatic --noinput
```

---

## 🔴 第四步：Redis配置

### 1. 安装Redis

**Windows:**
```bash
# 下载Redis for Windows
# https://github.com/tporadowski/redis/releases
# 解压后运行 redis-server.exe
```

**Ubuntu/Debian:**
```bash
sudo apt install redis-server
sudo systemctl start redis
sudo systemctl enable redis
```

**macOS:**
```bash
brew install redis
brew services start redis
```

### 2. 验证Redis

```bash
redis-cli ping
# 应该返回: PONG
```

---

## 🎯 第五步：智谱AI配置

### 1. 注册智谱AI账号

访问: https://open.bigmodel.cn/

- 使用手机号注册
- 实名认证（秒过）
- 新用户赠送**2500万tokens**免费额度

### 2. 获取API Key

- 登录控制台
- 进入"API Keys"页面
- 点击"创建新的API Key"
- 复制API Key

### 3. 配置到Django

编辑 `config/settings.py`:
```python
ZHIPU_API_KEY = "your-actual-api-key-here"  # 粘贴你的API Key
```

### 4. 测试LLM功能

```bash
python manage.py shell

>>> from utils.llm_parser import parse_announcement_content
>>> result = parse_announcement_content("某单位采购办公设备，预算50万元...")
>>> print(result)
```

---

## 🚀 第六步：启动服务

### 方式一：使用快速启动脚本（推荐）

**Windows:**
```bash
# 双击运行
start_server.bat
```

**Linux/Mac:**
```bash
chmod +x start_server.sh
./start_server.sh
```

### 方式二：手动启动

**终端1 - Django服务器:**
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
python manage.py runserver 0.0.0.0:8000
```

**终端2 - Redis (如果未自启动):**
```bash
redis-server
```

**终端3 - Celery Worker:**
```bash
cd backend
source venv/bin/activate
celery -A config worker -l info
```

**终端4 - Celery Beat (定时任务):**
```bash
cd backend
source venv/bin/activate
celery -A config beat -l info
```

---

## 🌐 访问系统

启动成功后访问：

- **API接口**: http://localhost:8000/api/
- **API文档 (Swagger)**: http://localhost:8000/swagger/
- **API文档 (ReDoc)**: http://localhost:8000/redoc/
- **Django管理后台**: http://localhost:8000/admin/

### 默认管理员账号
- 用户名: admin
- 密码: （你创建时设置的密码）

---

## 🧪 第七步：测试API

### 1. 测试公告列表接口

```bash
curl http://localhost:8000/api/announcements/
```

### 2. 使用Swagger测试

访问 http://localhost:8000/swagger/

- 可以直接在线测试所有API
- 查看请求/响应格式
- 生成示例代码

### 3. 测试爬虫任务

访问 http://localhost:8000/admin/

- 登录管理后台
- 进入"爬虫任务"
- 查看/创建/管理爬虫任务

---

## 📦 第八步：数据库迁移（如果修改了模型）

```bash
# 检测模型变化
python manage.py makemigrations

# 应用迁移
python manage.py migrate

# 查看迁移历史
python manage.py showmigrations
```

---

## 🔧 开发工具推荐

### VSCode插件
- Python
- Django
- MySQL
- REST Client (测试API)
- GitLens (Git可视化)

### PyCharm配置
- 设置Django项目
- 配置数据库连接
- 启用Django支持

---

## 🐛 常见问题排查

### 问题1: 数据库连接失败
```bash
# 检查MySQL是否运行
mysql -u root -p

# 检查配置文件中的密码是否正确
# config/settings.py -> DATABASES
```

### 问题2: Redis连接失败
```bash
# 检查Redis是否运行
redis-cli ping

# Windows: 确保redis-server.exe正在运行
# Linux: sudo systemctl status redis
```

### 问题3: Celery启动报错
```bash
# 确保Redis正在运行
# 检查config/celery.py配置
# 查看错误日志
```

### 问题4: API返回500错误
```bash
# 查看Django日志
tail -f backend/logs/django.log

# 开启DEBUG模式查看详细错误
# config/settings.py -> DEBUG = True
```

### 问题5: LLM解析失败
```bash
# 检查API Key是否正确
# 检查网络连接
# 查看免费额度是否用完
# https://open.bigmodel.cn/usercenter/apikeys
```

---

## 📊 性能优化建议

### 1. 数据库优化
```sql
-- 定期分析表
ANALYZE TABLE tb_announcement;

-- 查看慢查询
SHOW VARIABLES LIKE 'slow_query_log';
SET GLOBAL slow_query_log = 'ON';
```

### 2. Redis缓存
```python
# 已在settings.py配置缓存
# 热门数据会自动缓存5分钟
```

### 3. Celery并发
```bash
# 增加worker数量
celery -A config worker -l info --concurrency=4
```

---

## 🔒 安全建议

### 生产环境必做：

1. **修改SECRET_KEY**
```python
# config/settings.py
SECRET_KEY = 'your-unique-secret-key-here'
```

2. **关闭DEBUG模式**
```python
DEBUG = False
ALLOWED_HOSTS = ['your-domain.com', 'your-ip']
```

3. **使用环境变量**
```bash
# 创建 .env 文件
pip install python-dotenv

# .env
DATABASE_PASSWORD=your_password
ZHIPU_API_KEY=your_api_key
SECRET_KEY=your_secret_key
```

4. **设置HTTPS**
```python
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```

---

## 🎓 下一步

1. ✅ 后端API已完成 → 测试所有接口
2. ⏳ 开发Scrapy爬虫 → 采集真实数据
3. ⏳ 开发React前端 → 用户界面
4. ⏳ 集成LLM解析 → 智能化提取

---

## 📞 技术支持

遇到问题？

1. 查看日志: `backend/logs/django.log`
2. 查看Celery日志
3. 检查系统状态:
   - MySQL: `systemctl status mysql`
   - Redis: `systemctl status redis`
4. 联系指导老师或同学

---

**祝开发顺利！🎉**
