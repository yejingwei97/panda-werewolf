# 统一配置说明

## 📋 概述

所有配置项已统一到 `.env` 文件中，通过 `panda_werewolf/config.py` 统一管理。

## 🎯 配置结构

统一配置包含三个部分：

1. **API Keys 配置** (`APIKeysConfig`)
   - 千问、DeepSeek、OpenAI、Claude 等服务的 API Keys

2. **模型参数配置** (`ModelSettings`)
   - 各模型的 temperature、max_tokens、base_url 等参数

3. **游戏配置** (`GameConfig`)
   - 玩家数量、模型分配策略、回放设置等

## 🔧 配置方式

### 1. 创建配置文件

```bash
# 复制配置模板
cp .env.example .env

# 编辑配置文件
vim .env  # 或使用你喜欢的编辑器
```

### 2. 配置 API Keys

所有 API Keys 支持 3 种配置方式（优先级从高到低）：

**方式1：多个 Keys（推荐）**
```bash
QIANWEN_API_KEYS=key1,key2,key3
DEEPSEEK_API_KEYS=key1,key2
```

**方式2：多个环境变量**
```bash
QIANWEN_API_KEY_0=key1
QIANWEN_API_KEY_1=key2
QIANWEN_API_KEY_2=key3
```

**方式3：单个 Key**
```bash
QIANWEN_API_KEY=your-key-here
```

### 3. 配置模型参数

```bash
# 千问模型配置
QIANWEN_MODEL=qwen-plus
QIANWEN_TEMPERATURE=0.7
QIANWEN_MAX_TOKENS=2000

# DeepSeek Chat 配置
DEEPSEEK_TEMPERATURE=0.7
DEEPSEEK_MAX_TOKENS=2000
```

### 4. 配置游戏设置

```bash
# 默认玩家数量
GAME_NUM_PLAYERS=12

# 回放设置
GAME_ENABLE_REPLAY=true
GAME_REPLAY_SAVE_PATH=replays
```

## 💻 代码中使用

### 获取配置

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
```

### 配置加载顺序

配置加载优先级（从高到低）：

1. **环境变量** - 系统环境变量
2. **.env 文件** - 项目根目录的 `.env` 文件
3. **默认值** - 代码中的默认值

## 📝 配置项说明

### API Keys 配置

| 配置项 | 说明 | 必需 |
|--------|------|------|
| `QIANWEN_API_KEYS` | 千问 API Keys（逗号分隔） | ✅ |
| `DEEPSEEK_API_KEYS` | DeepSeek API Keys（逗号分隔） | ❌ |
| `DEEPSEEK_REASONER_API_KEYS` | DeepSeek Reasoner API Keys | ❌ |

### 模型参数配置

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `QIANWEN_MODEL` | 千问模型名称 | `qwen-plus` |
| `QIANWEN_TEMPERATURE` | 千问温度参数 | `0.7` |
| `QIANWEN_MAX_TOKENS` | 千问最大token数 | `2000` |
| `DEEPSEEK_TEMPERATURE` | DeepSeek Chat 温度参数 | `0.7` |
| `DEEPSEEK_MAX_TOKENS` | DeepSeek Chat 最大token数 | `2000` |

### 游戏配置

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `GAME_NUM_PLAYERS` | 默认玩家数量 | `12` |
| `GAME_ENABLE_REPLAY` | 是否启用回放 | `true` |
| `GAME_REPLAY_SAVE_PATH` | 回放保存路径 | `replays` |

**注意**：模型分配策略固定为轮询分配（round_robin），无需配置。

## 🔄 向后兼容

统一配置系统完全向后兼容：

- ✅ 仍然支持从环境变量读取配置
- ✅ 仍然支持旧的配置方式（`QIANWEN_API_KEY`、`DEEPSEEK_API_KEY` 等）
- ✅ 如果统一配置中没有找到配置，会自动回退到环境变量

## 🆘 故障排查

### 问题1：配置未生效

**解决方案**：
1. 确认 `.env` 文件在项目根目录
2. 确认配置项名称拼写正确
3. 重启程序以重新加载配置

### 问题2：找不到 API Keys

**解决方案**：
1. 检查 `.env` 文件是否存在
2. 检查 API Keys 配置是否正确
3. 确认启动脚本正确加载了 `.env` 文件

### 问题3：配置格式错误

**解决方案**：
1. 参考 `.env.example` 文件
2. 确保没有多余的空格或引号
3. 确保使用正确的分隔符（逗号分隔多个 keys）

## 📚 相关文档

- [API_KEY_SETUP.md](../API_KEY_SETUP.md) - API Key 详细配置指南（包含快速开始）
- `.env.example` - 配置模板文件

