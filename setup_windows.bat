@echo off
chcp 65001 >nul
title 政府采购平台 - Windows一键配置向导
color 0A

echo ╔════════════════════════════════════════════════════════╗
echo ║     广东政府采购信息智能分析平台                        ║
echo ║          Windows 一键配置向导                           ║
echo ╚════════════════════════════════════════════════════════╝
echo.
echo 作者: 劳晏靖 (2420601305)
echo.
pause

:MENU
cls
echo ════════════════════════════════════════════════════════
echo   请选择要执行的操作
echo ════════════════════════════════════════════════════════
echo.
echo   [1] 环境检查 - 检查Python、MySQL、Redis是否安装
echo   [2] 安装Python依赖 - 安装后端所需包
echo   [3] 配置数据库 - 引导配置MySQL密码和API Key
echo   [4] 初始化数据库 - 创建数据表
echo   [5] 创建管理员账号
echo   [6] 启动所有服务（Django + Redis + Celery）
echo   [7] 仅启动Django服务器
echo   [8] 测试系统 - 打开浏览器访问
echo   [0] 退出
echo.
set /p choice=请输入选项 (0-8): 

if "%choice%"=="1" goto CHECK_ENV
if "%choice%"=="2" goto INSTALL_DEPS
if "%choice%"=="3" goto CONFIG_SETTINGS
if "%choice%"=="4" goto INIT_DB
if "%choice%"=="5" goto CREATE_ADMIN
if "%choice%"=="6" goto START_ALL
if "%choice%"=="7" goto START_DJANGO
if "%choice%"=="8" goto TEST_SYSTEM
if "%choice%"=="0" goto END
goto MENU

:CHECK_ENV
cls
echo ════════════════════════════════════════════════════════
echo   环境检查
echo ════════════════════════════════════════════════════════
echo.

echo [1/4] 检查Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python未安装
    echo    下载地址: https://www.python.org/downloads/
    echo    ⚠️ 安装时务必勾选 "Add Python to PATH"
) else (
    python --version
    echo ✅ Python已安装
)
echo.

echo [2/4] 检查MySQL...
mysql --version >nul 2>&1
if errorlevel 1 (
    echo ❌ MySQL未安装或未添加到PATH
    echo    下载地址: https://dev.mysql.com/downloads/mysql/
) else (
    mysql --version
    echo ✅ MySQL已安装
)
echo.

echo [3/4] 检查Redis...
if exist "C:\redis\redis-server.exe" (
    echo ✅ Redis已安装 (C:\redis\)
) else (
    echo ❌ Redis未找到
    echo    下载地址: https://github.com/tporadowski/redis/releases
    echo    建议解压到: C:\redis\
)
echo.

echo [4/4] 检查Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js未安装
    echo    下载地址: https://nodejs.org/
) else (
    node --version
    echo ✅ Node.js已安装
)
echo.

echo ════════════════════════════════════════════════════════
pause
goto MENU

:INSTALL_DEPS
cls
echo ════════════════════════════════════════════════════════
echo   安装Python依赖
echo ════════════════════════════════════════════════════════
echo.

cd /d "%~dp0backend"

echo [1/3] 检查虚拟环境...
if exist "venv\" (
    echo ✅ 虚拟环境已存在
) else (
    echo 📦 正在创建虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo ❌ 创建虚拟环境失败！
        pause
        goto MENU
    )
    echo ✅ 虚拟环境创建成功
)
echo.

echo [2/3] 激活虚拟环境...
call venv\Scripts\activate
echo.

echo [3/3] 安装依赖包（可能需要5-10分钟）...
echo 💡 提示: 如果速度很慢，请按Ctrl+C取消，然后使用清华镜像：
echo    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
echo.
pip install --upgrade pip
pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ⚠️ 部分依赖安装失败！
    echo.
    echo 常见问题:
    echo   1. mysqlclient安装失败 → 使用pymysql替代
    echo   2. 网络问题 → 使用国内镜像
    echo.
    set /p fix_mysql=是否自动修复mysqlclient问题? (Y/N): 
    if /i "%fix_mysql%"=="Y" (
        pip install pymysql
        echo.
        echo ✅ 已安装pymysql
        echo 📝 请在 config\__init__.py 文件开头添加:
        echo    import pymysql
        echo    pymysql.install_as_MySQLdb()
    )
) else (
    echo.
    echo ✅ 所有依赖安装成功！
)
echo.

pause
goto MENU

:CONFIG_SETTINGS
cls
echo ════════════════════════════════════════════════════════
echo   配置系统
echo ════════════════════════════════════════════════════════
echo.
echo 需要配置两个重要信息:
echo   1. MySQL数据库密码
echo   2. 智谱AI的API Key (可选,用于LLM功能)
echo.

cd /d "%~dp0backend"

echo 📝 当前配置文件: backend\config\settings.py
echo.

set /p db_password=请输入你的MySQL root密码: 
set /p api_key=请输入智谱AI API Key (直接回车跳过): 

echo.
echo ════════════════════════════════════════════════════════
echo   配置预览
echo ════════════════════════════════════════════════════════
echo   MySQL密码: %db_password%
if "%api_key%"=="" (
    echo   API Key: [未配置] - LLM功能将不可用
) else (
    echo   API Key: %api_key%
)
echo ════════════════════════════════════════════════════════
echo.

set /p confirm=确认配置? (Y/N): 
if /i not "%confirm%"=="Y" goto MENU

echo.
echo 📝 正在修改配置文件...

powershell -Command "(Get-Content config\settings.py) -replace 'PASSWORD.*your_password', 'PASSWORD'': ''%db_password%',' | Set-Content config\settings.py"

if not "%api_key%"=="" (
    powershell -Command "(Get-Content config\settings.py) -replace 'ZHIPU_API_KEY = .*', 'ZHIPU_API_KEY = \"%api_key%\"' | Set-Content config\settings.py"
)

echo ✅ 配置已更新!
echo.
echo 💡 智谱AI API Key获取方法:
echo    1. 访问 https://open.bigmodel.cn/
echo    2. 注册并实名认证
echo    3. 进入"API Keys"页面创建
echo    4. 新用户赠送2500万tokens(够用到毕业)
echo.

pause
goto MENU

:INIT_DB
cls
echo ════════════════════════════════════════════════════════
echo   初始化数据库
echo ════════════════════════════════════════════════════════
echo.

cd /d "%~dp0"

set /p db_password=请输入MySQL root密码: 

echo.
echo 📦 正在初始化数据库...
echo.

mysql -u root -p%db_password% < database\init_database.sql

if errorlevel 1 (
    echo ❌ 数据库初始化失败！
    echo.
    echo 可能的原因:
    echo   1. MySQL密码错误
    echo   2. MySQL服务未启动
    echo   3. 文件路径问题
    echo.
    echo 💡 手动初始化方法:
    echo    1. 打开CMD,输入: mysql -u root -p
    echo    2. 输入密码后,执行: source database/init_database.sql
) else (
    echo ✅ 数据库初始化成功！
    echo.
    echo 已创建:
    echo   - 数据库: gov_procurement
    echo   - 8张数据表
    echo   - 2个视图
    echo   - 示例数据
)
echo.

pause
goto MENU

:CREATE_ADMIN
cls
echo ════════════════════════════════════════════════════════
echo   创建管理员账号
echo ════════════════════════════════════════════════════════
echo.

cd /d "%~dp0backend"

echo 激活虚拟环境...
call venv\Scripts\activate

echo.
echo 💡 建议管理员信息:
echo    用户名: admin
echo    密码: admin123456 (或你自己的密码)
echo    邮箱: admin@example.com
echo.

python manage.py createsuperuser

if errorlevel 1 (
    echo.
    echo ❌ 创建失败！可能的原因:
    echo   1. 数据库未初始化
    echo   2. 虚拟环境未激活
    echo   3. 依赖未安装
) else (
    echo.
    echo ✅ 管理员账号创建成功！
    echo    登录地址: http://localhost:8000/admin/
)
echo.

pause
goto MENU

:START_ALL
cls
echo ════════════════════════════════════════════════════════
echo   启动所有服务
echo ════════════════════════════════════════════════════════
echo.

echo [1/4] 启动Redis...
tasklist | find /i "redis-server.exe" >nul
if errorlevel 1 (
    if exist "C:\redis\redis-server.exe" (
        start "Redis服务器" "C:\redis\redis-server.exe"
        timeout /t 2 >nul
        echo ✅ Redis已启动
    ) else (
        echo ❌ Redis未找到! 请先安装Redis
        echo    下载: https://github.com/tporadowski/redis/releases
        pause
        goto MENU
    )
) else (
    echo ✅ Redis已运行
)
echo.

echo [2/4] 检查MySQL...
sc query MySQL80 | find "RUNNING" >nul
if errorlevel 1 (
    echo ❌ MySQL未运行! 请启动MySQL服务
    echo    方法: Win+R → services.msc → 找到MySQL80 → 启动
    pause
    goto MENU
) else (
    echo ✅ MySQL已运行
)
echo.

cd /d "%~dp0backend"
call venv\Scripts\activate

echo [3/4] 启动Celery Worker...
start "Celery Worker" cmd /k "cd /d %~dp0backend && venv\Scripts\activate && celery -A config worker -l info -P eventlet"
timeout /t 2 >nul
echo ✅ Celery Worker已启动（新窗口）
echo.

echo [4/4] 启动Django服务器...
echo.
echo ════════════════════════════════════════════════════════
echo   🎉 所有服务已启动！
echo ════════════════════════════════════════════════════════
echo.
echo   📊 API文档: http://localhost:8000/swagger/
echo   🔐 管理后台: http://localhost:8000/admin/
echo   📡 Django日志: backend\logs\django.log
echo.
echo   按 Ctrl+C 停止Django服务器
echo ════════════════════════════════════════════════════════
echo.

python manage.py runserver 0.0.0.0:8000

goto MENU

:START_DJANGO
cls
echo ════════════════════════════════════════════════════════
echo   启动Django开发服务器
echo ════════════════════════════════════════════════════════
echo.

cd /d "%~dp0backend"
call venv\Scripts\activate

echo 正在启动...
echo.
echo ════════════════════════════════════════════════════════
echo   🎉 Django服务器已启动！
echo ════════════════════════════════════════════════════════
echo.
echo   📊 API文档: http://localhost:8000/swagger/
echo   🔐 管理后台: http://localhost:8000/admin/
echo.
echo   按 Ctrl+C 停止服务器
echo ════════════════════════════════════════════════════════
echo.

python manage.py runserver 0.0.0.0:8000

goto MENU

:TEST_SYSTEM
cls
echo ════════════════════════════════════════════════════════
echo   测试系统
echo ════════════════════════════════════════════════════════
echo.

echo 正在打开浏览器...
echo.

start http://localhost:8000/swagger/
timeout /t 2 >nul
start http://localhost:8000/admin/

echo ✅ 已在浏览器打开:
echo    - API文档 (Swagger)
echo    - 管理后台
echo.
echo 💡 测试步骤:
echo    1. 在Swagger页面测试API接口
echo    2. 在管理后台用admin账号登录
echo    3. 查看公告数据
echo.

pause
goto MENU

:END
cls
echo.
echo 感谢使用! 祝你毕设顺利! 🎓
echo.
timeout /t 2 >nul
exit
