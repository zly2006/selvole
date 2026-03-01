#!/bin/bash

# Telegram AI Code Assistant Bot - 启动脚本

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

echo "==============================================="
echo "Telegram AI Code Assistant Bot"
echo "==============================================="

# Check .env
if [ ! -f ".env" ]; then
    echo "❌ .env 文件不存在"
    echo "请执行: cp .env.example .env"
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
REQUIRED_VERSION="3.13"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Python版本不符: 需要 >= $REQUIRED_VERSION, 当前 $PYTHON_VERSION"
    exit 1
fi

echo "✅ Python $PYTHON_VERSION"

# Check dependencies
if ! python3 -c "import telegram" 2>/dev/null; then
    echo "❌ 缺少依赖，请执行: uv sync"
    exit 1
fi

echo "✅ 依赖检查通过"

# Check Android SDK
if ! grep -q "ANDROID_SDK_DIR" .env; then
    echo "⚠️  未配置 ANDROID_SDK_DIR，编译可能失败"
fi

# Start bot
echo ""
echo "🚀 启动Bot..."
echo ""

python3 main.py
