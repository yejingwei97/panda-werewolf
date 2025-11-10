# AI 狼人杀游戏

基于大语言模型的智能狼人杀游戏系统，支持多种AI模型，实现完整的游戏逻辑和推理能力。

## ✨ 特性

- 🤖 **多模型支持** - 支持千问、DeepSeek Chat、DeepSeek-Reasoner等多种AI模型
- 🎮 **完整游戏规则** - 实现标准12人局（4村民、4狼人、预女猎白）
- 🧠 **智能推理** - AI玩家能够分析局势、进行推理和做出决策
- 📊 **复盘系统** - 自动生成详细的游戏复盘（JSON和文本格式）
- 🔧 **灵活配置** - 支持自定义角色配置、模型分配等

## 🚀 快速开始

### 1. 安装依赖

```bash
# 克隆项目
cd /path/to/panda_werewolf

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 安装 panda_common（如果需要）
pip install -e ../panda_factor/panda_common
```

### 2. 配置 API Key

选择以下方式之一配置API密钥：

#### 方式A：使用 DeepSeek（推荐）

```bash
export DEEPSEEK_API_KEY=sk-2c963c0801d249848edc9ed5b4c938ae
```

#### 方式B：使用阿里云千问

```bash
export QIANWEN_API_KEYS=sk-your-key1,sk-your-key2,sk-your-key3
```

#### 方式C：使用 .env 文件

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 API Keys
```

详细配置请查看 [API_KEY_SETUP.md](API_KEY_SETUP.md)

### 3. 运行游戏

```bash
# 使用启动脚本（推荐）
./run.sh

# 或直接运行
python -m panda_werewolf
```

## 🎯 支持的AI模型

| 模型 | 提供商 | 特点 | 配置 |
|------|--------|------|------|
| qwen-plus | 阿里云 | 通用对话 | QIANWEN_API_KEY |
| deepseek-chat | DeepSeek | 快速响应 | DEEPSEEK_API_KEY |
| deepseek-reasoner | DeepSeek | 深度推理 | DEEPSEEK_API_KEY |
| claude-opus-3 | Anthropic | 高质量对话 | 🔜 即将支持 |
| gpt-5 | OpenAI | 最新模型 | 🔜 即将支持 |

**推荐配置**：使用 DeepSeek-Reasoner，享受强大的推理能力！

详细说明请查看：
- [DeepSeek 配置指南](docs/DEEPSEEK_SETUP.md) 👈 推荐
- [模型扩展指南](docs/MODEL_EXTENSION_GUIDE.md)
- [模型快速开始](MODEL_QUICK_START.md)

## 📖 文档

### 快速开始
- [README](README.md) - 本文件
- [API Key配置](API_KEY_SETUP.md) - API密钥配置说明
- [模型快速开始](MODEL_QUICK_START.md) - 一分钟上手多模型

### 详细指南
- [DeepSeek 配置](docs/DEEPSEEK_SETUP.md) - DeepSeek模型配置指南
- [模型扩展](docs/MODEL_EXTENSION_GUIDE.md) - 如何接入新模型
- [角色扩展](docs/ROLE_EXTENSION_GUIDE.md) - 如何添加新角色
- [信息管理](docs/INFO_MANAGEMENT_README.md) - 信息权限系统

### 设计文档
- [技术设计](docs/TECHNICAL_DESIGN.md) - 整体架构
- [核心规则](docs/CORE_GAME_RULES.md) - 游戏规则
- [Prompt架构](docs/PROMPT_ARCHITECTURE.md) - Prompt系统设计
- [文档索引](docs/README_INDEX.md) - 所有文档索引

## 🎮 游戏说明

### 角色配置（12人局）

- 👥 **好人阵营** (8人)
  - 村民 × 4
  - 预言家 × 1（每晚验证一人身份）
  - 女巫 × 1（解药救人，毒药杀人）
  - 猎人 × 1（死后可开枪带人）
  - 白痴 × 1（被投票可翻牌不死）

- 🐺 **狼人阵营** (4人)
  - 狼人 × 4（夜晚协商刀人）

### 游戏流程

1. **竞选警长** - 玩家竞选，获得1.5票权和归票权
2. **夜晚阶段** - 狼人刀人、预言家验人、女巫用药
3. **白天阶段** - 依次发言、分析推理
4. **投票阶段** - 投票淘汰一人
5. **胜利判定** - 狼人全灭或狼人数≥好人数

### 复盘功能

每局游戏会自动生成复盘文件：
- `replays/replay_YYYYMMDD_HHMMSS_*.json` - JSON格式
- `replays/replay_YYYYMMDD_HHMMSS_*.txt` - 文本格式

## 🛠️ 项目结构

```
panda_werewolf/
├── panda_werewolf/          # 核心代码
│   ├── core/                # 游戏引擎
│   ├── models/              # 数据模型
│   ├── ai/                  # AI玩家
│   │   └── prompts/         # Prompt模块化管理
│   ├── phases/              # 游戏阶段
│   ├── services/            # LLM服务（多模型支持）
│   └── utils/               # 工具函数
├── docs/                    # 文档
├── replays/                 # 游戏复盘
├── logs/                    # 日志文件
└── tests/                   # 测试文件
```

## 🔧 高级功能

### 手动分配模型

```python
from panda_werewolf.services import get_model_manager

manager = get_model_manager()

# 为关键角色分配推理模型
manager.assign_model_to_player(1, "deepseek_reasoner")  # 预言家
manager.assign_model_to_player(3, "deepseek_reasoner")  # 女巫

# 其他玩家使用对话模型
for i in [2, 4, 5, 6, 7, 8, 9, 10, 11, 12]:
    manager.assign_model_to_player(i, "deepseek_chat")
```

### 自定义角色配置

详见 [docs/ROLE_EXTENSION_GUIDE.md](docs/ROLE_EXTENSION_GUIDE.md)

## 📊 开发

### 运行测试

```bash
python -m pytest tests/
```

### 查看日志

```bash
tail -f logs/panda_info_$(date +%Y%m%d).log
```

### 分析复盘

```bash
# 查看最新的复盘
ls -lt replays/*.txt | head -1 | awk '{print $9}' | xargs cat
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可

MIT License

## 🙏 致谢

感谢所有AI模型提供商：
- 阿里云千问
- DeepSeek
- Anthropic (即将支持)
- OpenAI (即将支持)

---

**开始你的AI狼人杀之旅！** 🎮

查看 [MODEL_QUICK_START.md](MODEL_QUICK_START.md) 快速上手。
