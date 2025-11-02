#!/bin/bash

# AI狼人杀游戏启动脚本 - 自动激活虚拟环境

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 检查虚拟环境是否存在
if [ ! -d "venv" ]; then
    echo "正在创建虚拟环境..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ 创建虚拟环境失败"
        exit 1
    fi
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 检查并安装依赖
echo "检查依赖..."
python -c "import openai" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "正在安装依赖包..."
    pip install --upgrade pip
    pip install openai aiohttp pyyaml python-dotenv
fi

# 设置PYTHONPATH（自动检测panda_factor位置）
PARENT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
PANDA_FACTOR="$PARENT_DIR/panda_factor"
if [ -d "$PANDA_FACTOR" ]; then
    export PYTHONPATH="$PANDA_FACTOR/panda_common:$PANDA_FACTOR/panda_llm:$PYTHONPATH"
else
    # 如果找不到，使用固定路径（兼容性）
    export PYTHONPATH=/Users/raymond/python3/panda_factor/panda_common:/Users/raymond/python3/panda_factor/panda_llm:$PYTHONPATH
fi

# 运行游戏
echo ""
echo "============================================================"
echo "启动AI狼人杀游戏（使用千问模型）"
echo "============================================================"
echo ""

python start_game.py

# 游戏结束后，可选：自动退出虚拟环境
# deactivate

