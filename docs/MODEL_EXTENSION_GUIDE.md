# 模型扩展使用指南

## 概述

系统现已支持多种AI模型，可以在游戏开始时为每个玩家分配不同的模型，支持模型包括：
- ✅ 阿里云千问 (qwen-plus)
- ✅ DeepSeek Chat
- ✅ DeepSeek-Reasoner (R1推理模型)
- 🔜 Claude Opus 3 (即将支持)
- 🔜 ChatGPT-5 (即将支持)

## 快速开始

### 1. 配置 API Keys

创建或编辑 `.env` 文件：

```bash
# DeepSeek 配置（已提供）
DEEPSEEK_API_KEY=sk-2c963c0801d249848edc9ed5b4c938ae

# 千问配置
QIANWEN_API_KEYS=sk-xxx,sk-yyy,sk-zzz
```

### 2. 在游戏中使用

#### 方式A: 自动分配（推荐）

系统会自动轮询分配所有可用模型给玩家：

```python
from panda_werewolf.core.game_engine import GameEngine

# 创建游戏（默认会自动分配模型）
engine = GameEngine(num_players=12)
await engine.run_game()
```

#### 方式B: 手动分配特定模型

```python
from panda_werewolf.services import get_model_manager

# 获取模型管理器
manager = get_model_manager()

# 手动分配
manager.assign_model_to_player(1, "deepseek_reasoner")  # 1号用DeepSeek-Reasoner
manager.assign_model_to_player(2, "qianwen_0")          # 2号用千问
manager.assign_model_to_player(3, "deepseek_chat")      # 3号用DeepSeek Chat

# 创建游戏
engine = GameEngine(num_players=12)
await engine.run_game()
```

## 支持的模型

### 1. 阿里云千问 (Qianwen)

```bash
# 环境变量
QIANWEN_API_KEYS=sk-xxx,sk-yyy,sk-zzz
# 或单个key
QIANWEN_API_KEY=sk-xxx
```

**特点**：
- 模型名称：`qwen-plus`
- 适合：通用对话和推理
- 成本：适中

### 2. DeepSeek Chat

```bash
# 环境变量
DEEPSEEK_API_KEY=sk-2c963c0801d249848edc9ed5b4c938ae
```

**特点**：
- 模型名称：`deepseek-chat`
- 适合：快速对话和决策
- 成本：较低

### 3. DeepSeek-Reasoner (R1)

```bash
# 环境变量（与DeepSeek Chat共用，或单独配置）
DEEPSEEK_API_KEYS=sk-xxx1,sk-xxx2
# 或单独配置（支持多个keys）
DEEPSEEK_REASONER_API_KEYS=sk-reasoner-key1,sk-reasoner-key2
```

**特点**：
- 模型名称：`deepseek-reasoner`  
- 适合：复杂推理和策略分析
- Temperature：固定为 1.0（模型要求）
- Max Tokens：建议 ≥ 4000（推理链较长）
- 成本：较高

**注意**：
- DeepSeek-Reasoner 会生成详细的推理过程
- 系统会自动提取最终答案（去除 `<think>...</think>` 标签）

### 4. Claude Opus (未来支持)

```bash
CLAUDE_API_KEY=sk-ant-xxx
```

### 5. ChatGPT-5 (未来支持)

```bash
OPENAI_API_KEY=sk-xxx
```

## 模型分配策略

### 轮询分配（默认）

按顺序循环分配所有可用模型（这是唯一支持的分配方式）：

```python
manager.auto_assign_models(player_ids)
```

示例（5个模型，12个玩家）：
- 玩家1-5: qianwen_0, qianwen_1, qianwen_2, deepseek_chat, deepseek_reasoner
- 玩家6-10: qianwen_0, qianwen_1, qianwen_2, deepseek_chat, deepseek_reasoner  
- 玩家11-12: qianwen_0, qianwen_1

## 查看配置

### 查看可用模型

```python
from panda_werewolf.services import get_model_manager

manager = get_model_manager()
models = manager.get_available_models()

for key, config in models.items():
    print(f"{key}: {config.provider.value}/{config.model_name}")
```

### 查看分配情况

```python
print(manager.get_model_summary())
```

输出示例：
```
模型配置摘要:
  可用模型数: 5
    - qianwen_0: qianwen/qwen-plus
    - qianwen_1: qianwen/qwen-plus
    - qianwen_2: qianwen/qwen-plus
    - deepseek_chat: deepseek/deepseek-chat
    - deepseek_reasoner: deepseek-reasoner/deepseek-reasoner
  已分配玩家数: 12
    - 玩家1: qianwen_0 (qianwen/qwen-plus)
    - 玩家2: qianwen_1 (qianwen/qwen-plus)
    ...
    - 玩家5: deepseek_reasoner (deepseek-reasoner/deepseek-reasoner)
```

## 扩展新模型

### 步骤1: 实现服务类

创建 `your_model_service.py`：

```python
from .base_llm_service import BaseLLMService, ModelConfig, ModelProvider

class YourModelService(BaseLLMService):
    def __init__(self, config: ModelConfig):
        super().__init__(config)
        # 初始化你的API客户端
        self._client = YourAPIClient(api_key=config.api_key)
    
    async def chat_completion(self, messages, temperature=None, max_tokens=None, **kwargs):
        # 实现你的API调用逻辑
        response = await self._client.chat(...)
        return response
    
    def get_provider_name(self):
        return "你的模型名称"
```

### 步骤2: 添加到模型管理器

在 `model_manager.py` 的 `_load_models_from_env()` 方法中添加：

```python
def _load_your_model(self):
    """加载你的模型"""
    api_key = os.getenv("YOUR_MODEL_API_KEY", None)
    if api_key:
        config = YourModelService.create_config(api_key=api_key)
        self._available_models["your_model"] = config
        logger.info("加载你的模型配置")
```

### 步骤3: 在 create_service 中添加支持

```python
def create_service(self, player_id: int) -> BaseLLMService:
    ...
    if config.provider == ModelProvider.YOUR_MODEL:
        return YourModelService(config)
    ...
```

## 测试

运行测试脚本验证配置：

```bash
python test_model_manager_full.py
```

## 注意事项

1. **API Key 安全**：
   - 不要将 API Key 提交到git
   - 使用 `.env` 文件（已在.gitignore中）

2. **模型限制**：
   - DeepSeek-Reasoner 的 temperature 必须为 1.0
   - 不同模型的 max_tokens 限制不同

3. **成本控制**：
   - 注意监控API调用成本
   - DeepSeek-Reasoner 成本较高（推理链长）

4. **性能差异**：
   - 不同模型的响应速度和质量会有差异
   - 建议先小规模测试再大规模使用

## 故障排查

### 问题1: 模型没有加载

检查环境变量是否正确设置：
```bash
echo $DEEPSEEK_API_KEY
echo $QIANWEN_API_KEYS
```

### 问题2: 导入错误

确保安装了 panda_common：
```bash
pip install -e ../panda_factor/panda_common
```

### 问题3: API调用失败

检查日志中的错误信息，确认：
- API Key 是否有效
- 网络连接是否正常
- API配额是否充足

