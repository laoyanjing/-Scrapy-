# 🪟 Windows系统部署指南 - 新手专用版

**专为Windows用户设计，保证能跑起来！**

---

## 📋 准备工作（30分钟）

### 第一步：下载必需软件

#### 1. Python 3.9+ ⭐⭐⭐⭐⭐
- **下载**：https://www.python.org/downloads/
- **版本**：Python 3.9 或更高
- **安装时注意**：
  - ✅ **务必勾选** "Add Python to PATH"
  - ✅ 选择 "Customize installation"
  - ✅ 勾选 "pip" 和 "Add Python to environment variables"

**验证安装**：
```cmd
# 打开CMD，输入：
python --version
# 应该显示：Python 3.9.x 或更高
```

#### 2. MySQL 8.0 ⭐⭐⭐⭐⭐
- **下载**：https://dev.mysql.com/downloads/mysql/
- **选择**：Windows (x86, 64-bit), ZIP Archive（或Installer）
- **安装时注意**：
  - ✅ 设置root密码（记住！后面要用）
  - ✅ 勾选 "Configure MySQL Server as a Windows Service"
  - ✅ 勾选 "Start the MySQL Server at System Startup"

**验证安装**：
```cmd
mysql --version
# 应该显示：mysql Ver 8.0.x
```

#### 3. Redis for Windows ⭐⭐⭐⭐
- **下载**：https://github.com/tporadowski/redis/releases
- **选择**：Redis-x64-xxx.zip
- **安装**：
  - 解压到 `C:\redis\`
  - 无需安装，直接可用

**验证**：
```cmd
cd C:\redis
redis-server.exe
# 应该看到Redis启动界面
# 按Ctrl+C停止
```

#### 4. Node.js 18+ ⭐⭐⭐⭐
- **下载**：https://nodejs.org/
- **选择**：LTS版本（推荐）
- **安装**：默认选项即可

**验证安装**：
```cmd
node --version
npm --version
```

---

## 🚀 一键部署（10分钟）

### 方法一：使用一键配置脚本（强烈推荐！）

1. **解压项目文件夹**
   - 将 `gov_procurement_platform` 解压到任意位置
   - 例如：`D:\Projects\gov_procurement_platform\`

2. **双击运行配置脚本**
   ```
   setup_windows.bat
   ```

3. **按菜单操作**
   ```
   [1] 环境检查 ← 先执行这个
   [2] 安装Python依赖
   [3] 配置数据库
   [4] 初始化数据库
   [5] 创建管理员账号
   [6] 启动所有服务
   ```

就这么简单！🎉

---

### 方法二：手动部署（了解每一步）

#### 步骤1：初始化数据库

```cmd
# 1. 打开CMD（Win+R 输入cmd）
cd /d D:\Projects\gov_procurement_platform

# 2. 登录MySQL
mysql -u root -p
# 输入你的MySQL密码

# 3. 执行初始化脚本
source database/init_database.sql

# 4. 验证
USE gov_procurement;
SHOW TABLES;
# 应该看到8张表

# 5. 退出MySQL
exit
```

#### 步骤2：安装Python依赖

```cmd
# 1. 进入backend目录
cd /d D:\Projects\gov_procurement_platform\backend

# 2. 创建虚拟环境
python -m venv venv

# 3. 激活虚拟环境
venv\Scripts\activate

# 4. 升级pip
python -m pip install --upgrade pip

# 5. 安装依赖（可能需要5-10分钟）
pip install -r requirements.txt
```

**如果mysqlclient安装失败**：
```cmd
# 方案1：使用pymysql替代
pip install pymysql

# 然后编辑 backend\config\__init__.py
# 在文件开头添加：
import pymysql
pymysql.install_as_MySQLdb()
```

**如果整体安装很慢**：
```cmd
# 使用清华镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### 步骤3：配置Django

**编辑文件**：`backend\config\settings.py`

用记事本或任何文本编辑器打开，修改两处：

```python
# 第89行左右 - 修改MySQL密码
DATABASES = {
    'default': {
        ...
        'PASSWORD': 'your_password',  # ← 改成你的MySQL密码
    }
}

# 第171行左右 - 配置智谱API（可选）
ZHIPU_API_KEY = "your-api-key-here"  # ← 改成你的API Key
```

**如何获取智谱API Key**：
1. 访问：https://open.bigmodel.cn/
2. 手机号注册
3. 实名认证（秒过）
4. 创建API Key
5. 复制粘贴

#### 步骤4：创建管理员

```cmd
# 确保在backend目录，虚拟环境已激活
python manage.py createsuperuser

# 按提示输入：
# Username: admin
# Email: admin@example.com
# Password: admin123456（或你自己的密码，至少8位）
```

#### 步骤5：启动服务

**打开3个CMD窗口**：

**CMD窗口1 - Django服务器**：
```cmd
cd /d D:\Projects\gov_procurement_platform\backend
venv\Scripts\activate
python manage.py runserver
```

**CMD窗口2 - Redis**：
```cmd
cd /d C:\redis
redis-server.exe
```

**CMD窗口3 - Celery Worker**（可选）：
```cmd
cd /d D:\Projects\gov_procurement_platform\backend
venv\Scripts\activate
pip install eventlet
celery -A config worker -l info -P eventlet
```

---

## 🌐 访问系统

启动成功后，打开浏览器访问：

### 1. API文档（Swagger）
http://localhost:8000/swagger/

- 可以测试所有API接口
- 查看请求/响应格式

### 2. 管理后台
http://localhost:8000/admin/

- 用户名：admin
- 密码：（你刚创建的密码）

### 3. API接口示例
http://localhost:8000/api/announcements/

- 应该返回JSON格式的公告列表
- 包含2条示例数据

---

## ✅ 验证安装成功

### 测试清单

- [ ] 打开 http://localhost:8000/swagger/ 能看到API文档
- [ ] 点击 `GET /api/announcements/`，点击"Try it out"，点击"Execute"
- [ ] 应该返回200状态码和数据
- [ ] 打开 http://localhost:8000/admin/ 能登录
- [ ] 能看到"公告管理"、"用户管理"等菜单

**全部打勾就说明安装成功！** ✅

---

## ❌ 常见错误解决

### 错误1："python不是内部或外部命令"

**原因**：Python没有添加到环境变量

**解决**：
1. 卸载Python
2. 重新安装，**勾选**"Add Python to PATH"
3. 重启CMD

### 错误2：mysqlclient安装失败

**完整错误信息**：
```
error: Microsoft Visual C++ 14.0 is required
```

**解决方案**：
```cmd
# 使用pymysql替代
pip install pymysql

# 编辑 backend\config\__init__.py
# 添加这两行：
import pymysql
pymysql.install_as_MySQLdb()
```

### 错误3：数据库连接失败

**错误信息**：
```
django.db.utils.OperationalError: (2003, "Can't connect to MySQL server")
```

**解决步骤**：
1. 检查MySQL服务是否运行
   - Win+R → `services.msc`
   - 找到MySQL80，右键启动
2. 检查密码是否正确
   - 修改 `settings.py` 中的密码
3. 测试MySQL连接
   ```cmd
   mysql -u root -p
   ```

### 错误4：Redis连接失败

**解决**：
```cmd
# 启动Redis
cd C:\redis
redis-server.exe

# 验证
redis-cli ping
# 应该返回：PONG
```

### 错误5：端口8000被占用

**错误信息**：
```
Error: That port is already in use.
```

**解决**：
```cmd
# 查找占用8000端口的程序
netstat -ano | findstr :8000

# 记下PID，然后杀死进程
taskkill /PID <PID号> /F

# 或者用其他端口启动
python manage.py runserver 8001
```

### 错误6：Celery启动报错

**Windows特有问题**

**解决**：
```cmd
# 安装eventlet
pip install eventlet

# 使用eventlet启动
celery -A config worker -l info -P eventlet
```

---

## 🎯 下一步做什么？

### 1. 测试API（5分钟）
- 访问 http://localhost:8000/swagger/
- 测试 `GET /api/announcements/`
- 测试 `GET /api/announcements/statistics/`

### 2. 测试管理后台（5分钟）
- 访问 http://localhost:8000/admin/
- 登录（admin账号）
- 查看公告列表
- 查看用户列表

### 3. 运行爬虫（10分钟）
```cmd
cd /d D:\Projects\gov_procurement_platform\spider

# 安装爬虫依赖
pip install scrapy beautifulsoup4 lxml pymysql redis

# 修改配置
# 编辑 gov_spider\settings.py
# 修改 MYSQL_PASSWORD

# 运行爬虫
python run_spider.py
```

### 4. 启动前端（10分钟）
```cmd
cd /d D:\Projects\gov_procurement_platform\frontend

# 安装依赖
npm install

# 启动
npm start
```

浏览器自动打开 http://localhost:3000

---

## 📞 还有问题？

### 自助解决
1. **查看日志**
   - Django日志：`backend\logs\django.log`
   - Scrapy日志：`spider\logs\scrapy.log`

2. **搜索错误**
   - 复制完整错误信息
   - Google搜索："Django + 错误信息"

3. **查看文档**
   - `USER_MANUAL.md` - 完整使用手册
   - `DEPLOYMENT_GUIDE.md` - 部署指南

### 联系我
把以下信息告诉我：
1. 完整的错误信息（截图或复制）
2. 你在执行哪一步
3. Windows版本

---

## 🎓 重要提醒

### 每次启动系统需要：
1. ✅ 启动MySQL（通常开机自启）
2. ✅ 启动Redis（手动）
3. ✅ 激活虚拟环境
4. ✅ 启动Django

**或者直接用启动脚本**：
```cmd
# 双击运行
setup_windows.bat
# 选择 [6] 启动所有服务
```

### 开发时建议：
- 用VS Code编辑代码
- 用Postman测试API
- 用Navicat管理MySQL
- 保持3个CMD窗口开着

---

**现在开始部署吧！有问题随时问我！** 💪
