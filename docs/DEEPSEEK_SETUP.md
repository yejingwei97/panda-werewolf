# DeepSeek 模型接入指南

⚠️ **重要提示**：本文档不再包含实际的 API Key，请从 DeepSeek 控制台获取您自己的 API Key。

## 快速配置（3步）

### 第0步：获取 API Key

1. 访问 [DeepSeek 控制台](https://platform.deepseek.com/)
2. 注册/登录账号
3. 在 API Keys 页面创建新的 API Key
4. 复制您的 API Key（格式：`sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`）

### 第1步：设置环境变量

支持3种配置方式（与千问配置方式统一）：

```bash
# 方式A: 使用 .env 文件（推荐 - 支持多个key）
echo 'DEEPSEEK_API_KEYS=your-key-1,your-key-2,your-key-3' >> .env

# 或者单个 key
echo 'DEEPSEEK_API_KEY=your-key-here' >> .env

# 方式B: 临时设置（当前终端会话）
export DEEPSEEK_API_KEYS=your-key-1,your-key-2,your-key-3

# 方式C: 永久设置（添加到 ~/.zshrc 或 ~/.bashrc）
echo 'export DEEPSEEK_API_KEYS=your-key-1,your-key-2,your-key-3' >> ~/.zshrc
source ~/.zshrc
```

**配置说明**：
- `DEEPSEEK_API_KEYS`: 多个key用逗号分隔（推荐，系统会自动分配给不同玩家）
- `DEEPSEEK_API_KEY_0`, `DEEPSEEK_API_KEY_1`, ...: 使用多个环境变量
- `DEEPSEEK_API_KEY`: 单个key（所有玩家共用）
- `DEEPSEEK_REASONER_API_KEYS`: 可选，为 Reasoner 模型单独配置key（如果不设置，会使用 DEEPSEEK 的key）

### 第2步：验证配置

```bash
# 检查环境变量
env | grep DEEPSEEK

# 运行测试脚本
venv/bin/python << 'EOF'
from panda_werewolf.services import get_model_manager

manager = get_model_manager()
print(manager.get_model_summary())
EOF
```

应该看到类似输出：
```
模型配置摘要:
  可用模型数: 4 (如果配置了2个key)
    - deepseek_chat: deepseek/deepseek-chat
    - deepseek_chat_1: deepseek/deepseek-chat
    - deepseek_reasoner: deepseek-reasoner/deepseek-reasoner
    - deepseek_reasoner_1: deepseek-reasoner/deepseek-reasoner
```

**注意**：
- 如果配置了多个 API key，每个 key 会创建对应的模型配置
- 系统会自动分配不同的 key 给不同的玩家，避免单个 key 的并发限制

### 第3步：运行游戏

```bash
# 使用启动脚本
./run.sh

# 或直接运行
venv/bin/python -m panda_werewolf
```

## 模型说明

### DeepSeek Chat
- **用途**: 通用对话模型，适合快速响应
- **成本**: 较低
- **速度**: 快
- **推荐场景**: 常规发言、简单决策

### DeepSeek-Reasoner (R1)
- **用途**: 深度推理模型，适合复杂策略分析  
- **成本**: 较高
- **速度**: 较慢（因为有推理过程）
- **推荐场景**: 复杂决策、战术分析

## 游戏中的分配

当你运行12人局时，系统会自动分配：

- 玩家1: deepseek_chat
- 玩家2: deepseek_reasoner 👈 使用推理模型
- 玩家3: deepseek_chat
- 玩家4: deepseek_reasoner 👈 使用推理模型
- ... (以此类推)

**推荐配置**：让预言家、女巫等关键角色使用 deepseek-reasoner，提高游戏质量！

## 手动指定玩家模型

如果你想让特定玩家使用特定模型：

```python
from panda_werewolf.services import get_model_manager
from panda_werewolf.core.game_engine import GameEngine

# 获取管理器
manager = get_model_manager()

# 手动分配
manager.assign_model_to_player(1, "deepseek_reasoner")  # 1号用推理模型
manager.assign_model_to_player(5, "deepseek_reasoner")  # 5号用推理模型
manager.assign_model_to_player(8, "deepseek_reasoner")  # 8号用推理模型

# 其他玩家用对话模型
for i in [2, 3, 4, 6, 7, 9, 10, 11, 12]:
    manager.assign_model_to_player(i, "deepseek_chat")

# 运行游戏
engine = GameEngine(num_players=12)
await engine.run_game()
```

## API 使用注意

### DeepSeek-Reasoner 特殊说明

1. **Temperature 参数**
   - 必须为 1.0（模型固定要求）
   - 系统会自动设置，无需手动调整

2. **推理过程**
   - 模型会返回 `<think>推理过程</think>\n最终答案`
   - 系统会自动提取最终答案

3. **Token 消耗**
   - 推理链会占用大量tokens
   - Max tokens 已设置为 4000+
   - 建议监控API使用量

### 成本估算

以12人局、3轮游戏为例：
- 总API调用次数：约 150-200 次
- 使用 DeepSeek Chat: 成本很低
- 使用 DeepSeek-Reasoner: 成本适中
- 混合使用: 推荐方案（平衡成本和质量）

## 故障排查

### 问题1: API Key无效

```
Error: API key is invalid
```

**解决**：检查API Key是否正确，是否有额度

### 问题2: 未检测到模型

```
模型配置摘要:
  可用模型数: 0
```

**解决**：确认环境变量已设置：
```bash
env | grep DEEPSEEK
```

### 问题3: 推理过程过长

```
Error: max_tokens exceeded
```

**解决**：已自动设置为8000，如果还不够可以调整：
```python
config = DeepSeekService.create_deepseek_reasoner_config(
    api_key="...",
    max_tokens=16000  # 增加限制
)
```

## 更多信息

- DeepSeek API 文档: https://platform.deepseek.com/docs
- 模型扩展指南: `docs/MODEL_EXTENSION_GUIDE.md`
- 配置示例: `.env.example`

