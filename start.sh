#!/bin/bash
# Dooit - 待办事项管理 启动脚本
cd "$(dirname "$0")"

# 检查前端是否已构建
if [ ! -d "frontend/dist" ]; then
    echo "📦 构建前端..."
    cd frontend
    npm install --silent
    npm run build
    cd ..
fi

# 检查 Python 依赖
python3 -c "import fastapi, uvicorn" 2>/dev/null || {
    echo "📦 安装 Python 依赖..."
    pip3 install -r requirements.txt -q
}

echo "🚀 启动 Dooit..."
echo "   访问: http://127.0.0.1:8370"
echo ""
python3 -m uvicorn backend.routes:app --host 0.0.0.0 --port 8370