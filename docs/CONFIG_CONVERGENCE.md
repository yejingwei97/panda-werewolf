# 配置收敛说明

## 📋 概述

所有工程配置已统一收敛到 `.env` 文件中，通过 `panda_werewolf/config.py` 统一管理。

## ✅ 已收敛的配置项

### 1. API Keys 配置
- ✅ 千问 API Keys (`QIANWEN_API_KEYS`)
- ✅ DeepSeek API Keys (`DEEPSEEK_API_KEYS`)
- ✅ DeepSeek Reasoner API Keys (`DEEPSEEK_REASONER_API_KEYS`)
- ✅ OpenAI API Keys (`OPENAI_API_KEYS`) - 未来支持
- ✅ Claude API Keys (`CLAUDE_API_KEYS`) - 未来支持

### 2. 模型参数配置
- ✅ 千问模型配置
  - `QIANWEN_MODEL`
  - `QIANWEN_BASE_URL`
  - `QIANWEN_TEMPERATURE`
  - `QIANWEN_MAX_TOKENS`
- ✅ DeepSeek Chat 模型配置
  - `DEEPSEEK_CHAT_MODEL`
  - `DEEPSEEK_CHAT_BASE_URL`
  - `DEEPSEEK_TEMPERATURE`
  - `DEEPSEEK_MAX_TOKENS`
- ✅ DeepSeek Reasoner 模型配置
  - `DEEPSEEK_REASONER_MODEL`
  - `DEEPSEEK_REASONER_BASE_URL`
  - `DEEPSEEK_REASONER_MAX_TOKENS`

### 3. 游戏配置
- ✅ 默认玩家数量 (`GAME_NUM_PLAYERS`)
- ✅ 默认板型 (`GAME_DEFAULT_BOARD`)
- ✅ 最大游戏轮次 (`GAME_MAX_ROUNDS`)
- ℹ️ 模型分配策略：固定为轮询分配（round_robin），无需配置
- ✅ 是否启用回放 (`GAME_ENABLE_REPLAY`)
- ✅ 回放保存路径 (`GAME_REPLAY_SAVE_PATH`)

### 4. 日志配置
- ✅ 日志级别 (`LOG_LEVEL`)
- ✅ 日志目录 (`LOG_DIR`)
- ✅ 控制台日志开关 (`LOG_CONSOLE_ENABLED`)
- ✅ 文件日志开关 (`LOG_FILE_ENABLED`)

## 📁 配置文件位置

### 主配置文件
- **`.env`** - 实际配置文件（需要用户创建，不应提交到 Git）
- **`.env.example`** - 配置模板文件（已提交到 Git）

### 配置加载代码
- **`panda_werewolf/config.py`** - 统一配置管理器
- **`panda_common/logger_config.py`** - 日志配置加载
- **`panda_werewolf/core/game_engine.py`** - 游戏引擎配置使用

## 🔧 配置加载流程

1. **初始化阶段**：
   - `Config.__init__()` 调用 `_load_dotenv()` 加载 `.env` 文件
   - 如果 `.env` 文件不存在，使用代码中的默认值

2. **配置读取优先级**（从高到低）：
   1. 环境变量（系统环境变量）
   2. `.env` 文件
   3. 代码中的默认值

3. **配置使用**：
   - 通过 `get_config()` 获取全局配置实例
   - 各模块从配置实例读取所需配置

## 📝 使用示例

### 创建配置文件

```bash
# 复制配置模板
cp .env.example .env

# 编辑配置文件
vim .env  # 或使用你喜欢的编辑器
```

### 在代码中使用配置

```python
from panda_werewolf.config import get_config

config = get_config()

# 访问 API Keys
qianwen_keys = config.api_keys.qianwen_keys
deepseek_keys = config.api_keys.deepseek_keys

# 访问模型参数
qianwen_temp = config.model_settings.qianwen_temperature
deepseek_temp = config.model_settings.deepseek_chat_temperature

# 访问游戏配置
num_players = config.game.default_num_players
max_rounds = config.game.max_rounds
replay_path = config.game.replay_save_path

# 访问日志配置（通过环境变量）
import os
log_level = os.getenv("LOG_LEVEL", "INFO")
log_dir = os.getenv("LOG_DIR", "logs")
```

## 🔄 配置更新历史

### 2024-11-09
- ✅ 将所有配置收敛到 `.env` 文件
- ✅ 更新 `logger_config.py` 从 `.env` 读取日志配置
- ✅ 更新 `game_engine.py` 从 `.env` 读取游戏配置
- ✅ 更新 `config.py` 支持所有配置项从 `.env` 读取
- ✅ 创建 `.env.example` 配置模板文件

## 📌 注意事项

1. **`.env` 文件不应提交到 Git**：
   - 已在 `.gitignore` 中忽略
   - 包含敏感的 API Keys 信息

2. **配置模板文件**：
   - `.env.example` 应提交到 Git
   - 包含所有配置项的说明和示例值

3. **向后兼容**：
   - 如果 `.env` 文件不存在，使用代码中的默认值
   - 支持从环境变量直接读取（不依赖 `.env` 文件）

4. **配置验证**：
   - 启动时会输出配置摘要日志
   - 检查关键配置项是否正确加载

## 🆘 故障排查

### 问题1：配置未生效

**解决方案**：
1. 确认 `.env` 文件在项目根目录
2. 确认配置项名称拼写正确（区分大小写）
3. 重启程序以重新加载配置
4. 查看启动日志中的配置摘要

### 问题2：找不到 API Keys

**解决方案**：
1. 检查 `.env` 文件是否存在
2. 检查 API Keys 配置是否正确（没有多余空格）
3. 确认启动脚本正确加载了 `.env` 文件
4. 查看日志中的 API Keys 加载信息

### 问题3：配置格式错误

**解决方案**：
1. 参考 `.env.example` 文件
2. 确保没有多余的空格或引号
3. 确保布尔值使用 `true`/`false`（小写）
4. 确保数值类型正确（整数、浮点数）

## 📚 相关文档

- [统一配置说明](UNIFIED_CONFIG.md)
- [API Key 设置指南](../API_KEY_SETUP.md)
- [配置安全说明](CONFIG_SECURITY.md)

