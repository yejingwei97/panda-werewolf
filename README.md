# AI狼人杀游戏

一个基于LLM的AI狼人杀游戏系统，支持12人局（默认）或9人局的完整狼人杀游戏。

## 功能特性

- ✅ 完整的游戏流程（夜晚、白天、投票、警长竞选、遗言）
- ✅ 12人局标准配置（4狼人+4村民+4神职）【默认】
- ✅ 9人局配置（3狼人+3村民+3神职）
- ✅ **狼人团队讨论机制**：每夜狼人可进行多轮讨论再决定攻击目标
- ✅ **智能AI发言**：AI玩家具有战术灵活性，支持多种策略（倒钩、冲锋、划水等）
- ✅ 完整的角色系统（狼人、村民、预言家、女巫、猎人、白痴）
- ✅ **警长系统**：支持警长归票、警徽流、移交警徽等完整机制
- ✅ **胜利条件智能提示**：狼人在满足胜利条件时会自动识别并快速决策
- ✅ 游戏状态管理和完整历史记录
- ✅ **游戏复盘系统**：自动保存JSON和文本格式复盘
- ✅ **Web UI界面**：基于Streamlit的可视化复盘查看界面
- ✅ 复盘分析系统（包含AI发言质量分析和改进建议）
- ✅ 游戏结束自动判定
- ✅ 并发游戏支持（支持同时运行多局游戏）

## 项目结构

```
panda_werewolf/
├── panda_werewolf/              # 主程序包
│   ├── __init__.py
│   ├── __main__.py              # 游戏入口（python -m panda_werewolf）
│   ├── core/                    # 核心模块
│   │   ├── game_engine.py       # 游戏引擎
│   │   └── game_state.py        # 游戏状态管理
│   ├── models/                  # 数据模型
│   │   ├── player.py            # 玩家模型
│   │   └── role.py              # 角色定义
│   ├── ai/                      # AI模块
│   │   ├── ai_player.py         # AI玩家
│   │   ├── prompt_builder.py    # 提示词构建（含战术灵活性配置）
│   │   └── decision_maker.py    # 决策解析
│   ├── phases/                  # 游戏阶段
│   │   ├── night_phase.py       # 夜晚阶段（狼人讨论、攻击）
│   │   ├── day_phase.py         # 白天阶段（发言顺序、死讯播报）
│   │   ├── sheriff_phase.py     # 警长竞选阶段
│   │   ├── voting_phase.py      # 投票阶段（警长1.5票、白痴技能）
│   │   ├── last_words_phase.py  # 遗言阶段
│   │   └── game_end_checker.py  # 结束判定
│   ├── services/                # 服务
│   │   ├── llm_service.py       # LLM服务封装
│   │   └── qianwen_service.py   # 千问模型服务
│   └── utils/                   # 工具
│       ├── formatter.py         # 输出格式化
│       └── game_replay.py       # 复盘保存（JSON/文本格式）
├── ui/                          # Web UI
│   ├── web_ui.py                # Streamlit可视化界面
│   └── README.md                # UI使用说明
├── replays/                     # 复盘文件目录
├── replay_analysis/             # 复盘分析报告
├── docs/                        # 详细文档
├── .vscode/                     # VS Code配置（自动激活环境）
│   ├── settings.json            # 自动使用虚拟环境
│   └── launch.json              # 调试配置
├── run.sh                       # 启动脚本（自动环境配置）
├── requirements.txt             # Python依赖
├── README.md                    # 本文档
└── README_SETUP.md              # 环境配置说明
```

## 安装

### 前置依赖

本项目依赖 `panda_common` 和 `panda_llm` 模块。您需要先安装这些依赖：

**方法1：如果panda_common和panda_llm已发布为包**
```bash
pip install panda-common panda-llm
```

**方法2：从panda_factor项目安装（开发模式）**
```bash
# 假设panda_factor项目在 ../panda_factor 目录
cd ../panda_factor/panda_common
pip install -e .

cd ../panda_llm
pip install -e .
```

### 安装本项目

```bash
cd /Users/raymond/python3/panda_werewolf
pip install -e .
```

或者使用requirements.txt：
```bash
pip install -r requirements.txt
pip install -e .
```

## 运行

### 方式1：VS Code 终端（最快 - 推荐）⭐

在 VS Code 中打开项目后，按 `` Ctrl+` `` 打开终端，直接运行：

```bash
python3 -m panda_werewolf
```

**优点**：
- ✅ VS Code 已自动激活虚拟环境和设置 PYTHONPATH
- ✅ 最快速，无需额外配置
- ✅ 支持调试功能（F5）

### 方式2：使用启动脚本

在项目根目录执行：

```bash
./run.sh
```

这个脚本会自动：
- 检查并创建虚拟环境（如果不存在）
- 激活虚拟环境
- 安装依赖
- 设置 PYTHONPATH
- 启动游戏

### 方式3：手动激活运行

```bash
cd /Users/raymond/python3/panda_werewolf
source venv/bin/activate
export PYTHONPATH=/Users/raymond/python3/panda_factor/panda_common:/Users/raymond/python3/panda_factor/panda_llm:$PYTHONPATH
python3 -m panda_werewolf
```

### 环境配置

项目已配置 VS Code 自动激活虚拟环境，详细说明请参考 [README_SETUP.md](README_SETUP.md)

## 游戏配置

### 12人局（默认）
- 4个狼人
- 4个村民
- 1个预言家
- 1个女巫
- 1个猎人
- 1个白痴

### 9人局
- 3个狼人
- 3个村民
- 1个预言家
- 1个女巫
- 1个猎人

## 游戏流程

1. **初始化**：分配角色并随机打乱
2. **第一夜**：
   - **狼人团队讨论**：所有狼人进行多轮讨论，协商攻击目标
   - 预言家查验一名玩家身份
   - 女巫行动（救人/毒人/不使用药水）
   - 应用夜晚结果（公布死亡/平安夜）
3. **第一轮白天**：
   - 公布死讯（上帝播报）
   - 首夜死亡玩家遗言
   - **警长竞选**：
     - 上警阶段：玩家决定是否竞选警长
     - 警上发言：候选人依次发言
     - 退水阶段：候选人可退出竞选
     - 投票阶段：所有玩家投票选警长
   - 玩家依次发言（警长最后发言）
   - 投票淘汰（警长拥有1.5票）
4. **后续轮次**：
   - **夜晚阶段**：
     - 狼人团队讨论并攻击
     - 预言家查验
     - 女巫行动
     - 应用夜晚结果
   - **白天阶段**：
     - 公布死讯和存活玩家信息
     - 玩家依次发言（按警左/警右，警长最后发言）
     - 投票淘汰
     - 如警长死亡，自动移交警徽
5. **结束判定**：
   - 实时检查胜利条件（狼人数量 >= 好人数量 或 所有狼人淘汰）
   - 自动保存游戏复盘
   - 输出游戏结果和统计信息

### 特殊机制

- **狼人讨论**：每夜狼人可进行2轮讨论，每个狼人提出建议，最终投票决定攻击目标
- **警长机制**：
  - 警长拥有1.5票投票权
  - 警长可进行归票和警徽流
  - 警长死亡时自动移交警徽给指定玩家（或丢失）
- **信息保密**：
  - 平安夜时，非女巫玩家无法得知被攻击目标
  - 各角色特权信息（查验结果、女巫行动）仅角色本人可见，除非公开表达
  - 女巫无解药时无法得知夜晚刀口

## 配置

游戏使用LLM服务生成AI发言和决策。需要在`panda_common`模块的配置文件中配置LLM相关参数。

如果panda_common的配置文件在 `../panda_factor/panda_common/panda_common/config.yaml`，请确保配置：

```yaml
LLM_API_KEY: your_api_key
LLM_MODEL: your_model
LLM_BASE_URL: your_base_url
```

或者在运行时通过环境变量设置：
```bash
export LLM_API_KEY=your_api_key
export LLM_MODEL=your_model
export LLM_BASE_URL=your_base_url
```

## 复盘系统

### 自动保存

游戏结束后会自动保存复盘文件到 `replays/` 目录：
- **JSON格式**：结构化数据，包含完整游戏历史，便于程序分析
- **文本格式**：人类可读的完整游戏记录，包含：
  - 玩家身份信息（复盘时可查看）
  - 完整的狼人讨论过程
  - 警长竞选和投票详情
  - 所有玩家发言和投票记录
  - 每轮存活玩家信息
  - 游戏结束判定理由

文件名格式：`replay_YYYYMMDD_HHMMSS_microseconds_pidX(utc-8).json/txt`
- 支持并发运行多局游戏（通过进程ID区分）

### 复盘分析

复盘分析报告保存在 `replay_analysis/` 目录，包含：
- 游戏流程问题分析
- AI发言质量分析
- 改进建议和优先级

### Web UI 查看复盘

使用 Streamlit Web UI 可视化查看复盘：

```bash
streamlit run ui/web_ui.py
```

功能包括：
- 📊 可视化玩家状态和角色信息
- 📝 完整的轮次和事件展示
- 🐺 狼人讨论过程高亮显示
- 🎯 警长竞选和投票详情
- 💬 所有发言和投票记录
- 🏁 游戏结束信息和判定理由

详细使用说明请参考 [ui/README.md](ui/README.md)

## 相关文档

### 快速开始
- [环境自动配置说明](README_SETUP.md) - VS Code 自动激活虚拟环境配置
- [Web UI使用指南](ui/README.md) - Streamlit 可视化复盘界面

### 详细文档

所有详细文档位于 [docs/](docs/) 目录：

- [项目完整总结与规划](docs/PROJECT_SUMMARY.md) - 项目概述、功能清单、后续规划
- [技术设计文档](docs/TECHNICAL_DESIGN.md) - 系统架构和技术方案
- [游戏流程修复说明](docs/GAME_FLOW_FIXES.md) - 游戏流程修复记录
- [新增功能说明](docs/NEW_FEATURES.md) - 新功能介绍
- [角色扩展指南](docs/ROLE_EXTENSION_GUIDE.md) - 如何添加新角色

### 项目结构

完整的项目结构说明请参考 [docs/DIRECTORY_STRUCTURE.md](docs/DIRECTORY_STRUCTURE.md)

## 技术方案

详细的技术方案请参考 [docs/TECHNICAL_DESIGN.md](docs/TECHNICAL_DESIGN.md)

完整项目总结和后续规划请参考 [docs/PROJECT_SUMMARY.md](docs/PROJECT_SUMMARY.md)

