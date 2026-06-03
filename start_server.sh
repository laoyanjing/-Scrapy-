#!/bin/bash

echo "========================================"
echo "广东政府采购信息智能分析平台 - 快速启动"
echo "========================================"
echo ""

cd "$(dirname "$0")/backend"

echo "[1/4] 激活虚拟环境..."
source venv/bin/activate

echo "[2/4] 检查数据库连接..."
python manage.py check

echo "[3/4] 应用数据库迁移..."
python manage.py migrate

echo "[4/4] 启动Django开发服务器..."
echo ""
echo "服务器将在 http://localhost:8000 启动"
echo "API文档: http://localhost:8000/swagger/"
echo "Django Admin: http://localhost:8000/admin/"
echo ""
echo "按 Ctrl+C 停止服务器"
echo ""

python manage.py runserver 0.0.0.0:8000
