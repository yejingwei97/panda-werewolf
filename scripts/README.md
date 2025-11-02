# 启动脚本说明

## 启动脚本

### run.sh（推荐）
自动创建虚拟环境、安装依赖并启动游戏的完整脚本。

**使用方法：**
```bash
cd /Users/raymond/python3/panda_werewolf
./scripts/run.sh
```

**功能：**
- ✅ 自动检查并创建虚拟环境
- ✅ 自动安装依赖
- ✅ 自动设置PYTHONPATH
- ✅ 启动游戏

### start_game.py
Python启动器，提供更详细的启动检查和错误处理。

**使用方法：**
```bash
cd /Users/raymond/python3/panda_werewolf
source venv/bin/activate  # 需要先激活虚拟环境
python scripts/start_game.py
```

**功能：**
- ✅ 检查依赖是否安装
- ✅ 检查虚拟环境
- ✅ 自动设置PYTHONPATH
- ✅ 运行游戏

## 其他启动方式

### 直接运行模块
```bash
cd /Users/raymond/python3/panda_werewolf
source venv/bin/activate
export PYTHONPATH=/path/to/panda_common:/path/to/panda_llm:$PYTHONPATH
python -m panda_werewolf
```

## 注意事项

1. 首次运行建议使用 `run.sh`，它会自动处理环境设置
2. 如果已激活虚拟环境，可以直接使用 `start_game.py`
3. 确保 `panda_common` 和 `panda_llm` 模块在PYTHONPATH中

