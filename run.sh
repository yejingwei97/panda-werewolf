#!/bin/bash

# AI狼人杀游戏启动脚本 - 自动激活虚拟环境并运行游戏
# 使用方法：./run.sh 或在项目根目录执行 bash run.sh

# 获取脚本所在目录（项目根目录）
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "============================================================"
echo "AI狼人杀游戏 - 自动环境配置"
echo "============================================================"
echo ""

# 检查虚拟环境是否存在
if [ ! -d "venv" ]; then
    echo "⚠️  虚拟环境不存在，正在创建..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ 创建虚拟环境失败"
        exit 1
    fi
    echo "✅ 虚拟环境创建成功"
fi

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 加载 .env 文件（如果存在）
if [ -f .env ]; then
    echo "📝 加载环境变量配置文件..."
    set -a  # 自动导出所有变量
    source .env
    set +a
else
    echo "⚠️  未找到 .env 文件，请确保已设置 QIANWEN_API_KEYS 环境变量"
    echo "   参考 .env.example 文件创建 .env 文件"
fi

# 检查并安装依赖
echo "📦 检查依赖包..."
python -c "import openai" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📥 正在安装依赖包..."
    pip install --upgrade pip -q
    pip install -r requirements.txt -q
    if [ $? -ne 0 ]; then
        echo "❌ 依赖安装失败，尝试基本安装..."
        pip install openai aiohttp pyyaml python-dotenv streamlit -q
    fi
    echo "✅ 依赖安装完成"
else
    echo "✅ 依赖已安装"
fi

# 设置PYTHONPATH（自动检测panda_factor位置）
PARENT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
PANDA_FACTOR="$PARENT_DIR/panda_factor"
if [ -d "$PANDA_FACTOR" ]; then
    export PYTHONPATH="$PANDA_FACTOR/panda_common:$PANDA_FACTOR/panda_llm:$PYTHONPATH"
    echo "✅ PYTHONPATH已设置: $PYTHONPATH"
else
    # 如果找不到，使用固定路径（兼容性）
    export PYTHONPATH=/Users/raymond/python3/panda_factor/panda_common:/Users/raymond/python3/panda_factor/panda_llm:$PYTHONPATH
    echo "⚠️  使用固定PYTHONPATH: $PYTHONPATH"
fi

echo ""
echo "============================================================"
echo "启动AI狼人杀游戏"
echo "============================================================"
echo ""

# 运行游戏
python3 -m panda_werewolf

# 游戏结束后保持虚拟环境激活状态（不执行deactivate）
