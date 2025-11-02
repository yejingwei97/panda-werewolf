# AI狼人杀游戏技术方案

## 1. 项目概述

### 1.1 项目目标
实现一个完整的AI狼人杀游戏系统，包含9个AI参与者，每个参与者能够：
- 遵循狼人杀游戏规则
- 基于自己的身份进行高质量发言
- 聆听并分析其他参与者的发言
- 遵守游戏顺序和规则
- 进行推理和投票决策

### 1.2 技术栈
- Python 3.x
- 基于现有 panda_llm 模块的 LLM 服务（OpenAI/DeepSeek API）
- 游戏逻辑引擎（状态机模式）
- 事件驱动架构

## 2. 系统架构设计

### 2.1 整体架构
```
panda_werewolf/
├── panda_werewolf/
│   ├── __init__.py
│   ├── __main__.py              # 游戏入口
│   ├── core/
│   │   ├── __init__.py
│   │   ├── game_engine.py       # 游戏引擎（核心状态机）
│   │   ├── game_state.py        # 游戏状态管理
│   │   └── game_rules.py        # 游戏规则定义
│   ├── models/
│   │   ├── __init__.py
│   │   ├── player.py            # 玩家模型
│   │   ├── role.py              # 角色定义
│   │   └── game_session.py     # 游戏会话模型
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── ai_player.py         # AI玩家核心类
│   │   ├── prompt_builder.py    # 提示词构建器
│   │   └── decision_maker.py    # 决策制定器
│   ├── phases/
│   │   ├── __init__.py
│   │   ├── night_phase.py       # 夜晚阶段
│   │   ├── day_phase.py         # 白天阶段
│   │   ├── voting_phase.py      # 投票阶段
│   │   └── game_end_checker.py  # 游戏结束判定
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── logger.py            # 日志工具
│   │   └── formatter.py         # 输出格式化
│   └── services/
│       ├── __init__.py
│       └── llm_service.py       # LLM服务封装
```

## 3. 核心模块详细设计

### 3.1 游戏状态管理 (game_state.py)

#### 功能职责
- 维护游戏全局状态
- 记录游戏历史
- 管理玩家状态（存活/死亡）
- 跟踪投票结果

#### 数据结构
```python
class GameState:
    - round_number: int                    # 当前轮次
    - phase: str                           # 当前阶段（night/day/voting/ended）
    - players: List[Player]                # 所有玩家列表
    - alive_players: List[Player]          # 存活玩家列表
    - dead_players: List[Player]           # 死亡玩家列表
    - game_history: List[GameEvent]        # 游戏历史事件
    - night_actions: Dict[str, Any]        # 夜晚行动记录
    - voting_records: List[VotingRecord]   # 投票记录
    - game_result: Optional[str]          # 游戏结果
```

### 3.2 游戏引擎 (game_engine.py)

#### 功能职责
- 控制游戏流程（状态机）
- 协调各个阶段执行
- 管理游戏循环
- 触发游戏结束判定

#### 核心流程
```
1. 初始化游戏
   ├── 分配角色
   ├── 初始化玩家
   └── 设置初始状态

2. 游戏循环
   ├── 夜晚阶段
   │   ├── 狼人行动（攻击目标选择）
   │   ├── 预言家行动（查验目标）
   │   └── 记录夜晚行动
   ├── 白天阶段
   │   ├── 公布死亡信息
   │   ├── 发言阶段（按顺序）
   │   │   ├── 每个存活玩家发言
   │   │   └── AI根据历史发言生成内容
   │   └── 投票阶段
   │       ├── 收集投票
   │       ├── 统计结果
   │       └── 执行淘汰
   └── 游戏结束判定
       ├── 检查胜利条件
       └── 返回游戏结果

3. 游戏结束
   └── 输出最终结果和游戏记录
```

### 3.3 角色系统 (role.py)

#### 角色定义
```python
class Role:
    - name: str              # 角色名称（狼人/村民/预言家）
    - team: str              # 阵营（好人/狼人）
    - night_action: bool     # 是否有夜晚行动
    - description: str       # 角色描述
    - win_condition: str     # 胜利条件
```

#### 角色列表
- **狼人 (Werewolf)**: 2个，夜晚可以攻击，目标：消灭所有好人
- **预言家 (Seer)**: 1个，夜晚可以查验，目标：找出狼人
- **村民 (Villager)**: 6个，无特殊能力，目标：找出狼人

### 3.4 AI玩家 (ai_player.py)

#### 功能职责
- 维护玩家记忆（历史发言和行动）
- 基于角色和游戏状态生成发言
- 做出决策（夜晚行动、投票）
- 分析其他玩家发言

#### 核心方法
```python
class AIPlayer:
    - generate_speech(context) -> str          # 生成发言
    - make_night_action(context) -> Any       # 夜晚行动决策
    - make_vote(context) -> int               # 投票决策
    - analyze_speech(speech, speaker) -> None # 分析他人发言
    - update_memory(event) -> None            # 更新记忆
```

#### 记忆结构
```python
class PlayerMemory:
    - my_role: str                             # 自己的角色
    - my_actions: List[Action]                 # 自己的行动记录
    - other_speeches: Dict[int, List[str]]     # 其他玩家的发言历史
    - suspicious_list: List[int]                # 怀疑列表
    - trusted_list: List[int]                  # 信任列表
    - night_info: Dict[str, Any]               # 夜晚获得的信息
```

### 3.5 提示词构建器 (prompt_builder.py)

#### 功能职责
- 根据游戏阶段和角色构建不同的提示词
- 整合游戏历史和上下文
- 生成结构化的LLM输入

#### 提示词模板

**发言阶段提示词**：
```
你是一名狼人杀游戏玩家（角色：{role}）。

游戏规则：
1. 狼人需要在夜间攻击，白天隐藏身份，投票淘汰好人
2. 村民需要在白天找出狼人并投票淘汰
3. 预言家可以在夜间查验玩家身份

当前游戏状态：
- 轮次：第 {round} 轮
- 当前阶段：{phase}
- 存活玩家：{alive_players}
- 已死亡玩家：{dead_players}

游戏历史：
{game_history}

你的记忆：
- 你的角色：{my_role}
- 你之前的发言：{my_speeches}
- 其他玩家的发言：{other_speeches}
- 你的怀疑对象：{suspicious_list}
- 你的信任对象：{trusted_list}

夜晚获得的信息：
{night_info}

当前发言顺序：你是第 {order} 个发言的玩家。

请根据以上信息，生成一段高质量的发言（100-200字）：
1. 分析当前局势
2. 表达你的观点和怀疑
3. 给出你的建议
4. 保持符合你的角色身份
```

**投票阶段提示词**：
```
基于当前游戏状态和所有发言，你需要投票淘汰一名玩家。
请给出你的投票目标和理由。
```

### 3.6 阶段管理模块

#### 3.6.1 夜晚阶段 (night_phase.py)
**功能**：
- 狼人选择攻击目标
- 预言家选择查验目标
- 记录夜晚行动

**执行流程**：
1. 通知所有玩家进入夜晚
2. 狼人玩家协商攻击目标（AI决策）
3. 预言家玩家选择查验目标（AI决策）
4. 执行夜晚行动并记录

#### 3.6.2 白天阶段 (day_phase.py)
**功能**：
- 公布夜晚结果
- 组织发言环节
- 管理发言顺序

**执行流程**：
1. 公布死亡信息
2. 确定发言顺序（从死者下一位开始）
3. 循环每个存活玩家发言
4. 收集所有发言到游戏状态

#### 3.6.3 投票阶段 (voting_phase.py)
**功能**：
- 收集玩家投票
- 统计投票结果
- 执行淘汰

**执行流程**：
1. 通知所有玩家进入投票
2. 收集每个玩家的投票目标
3. 统计得票数
4. 宣布被投票淘汰的玩家
5. 更新游戏状态

#### 3.6.4 游戏结束判定 (game_end_checker.py)
**功能**：
- 检查游戏胜利条件
- 判定游戏是否结束

**胜利条件**：
- 狼人阵营：狼人数量 >= 好人数量
- 好人阵营：所有狼人被淘汰

## 4. 数据流设计

### 4.1 发言生成流程
```
GameEngine (触发发言)
    ↓
DayPhase (确定发言玩家和顺序)
    ↓
AIPlayer.generate_speech()
    ↓
PromptBuilder.build_speech_prompt()
    ├── 整合游戏状态
    ├── 整合历史发言
    ├── 整合玩家记忆
    └── 生成完整提示词
    ↓
LLMService.chat_completion()
    ↓
返回发言内容
    ↓
GameState (记录发言)
    ↓
DayPhase (继续下一个玩家)
```

### 4.2 决策生成流程
```
GameEngine (触发决策)
    ↓
Phase (NightPhase/VotingPhase)
    ↓
AIPlayer.make_decision()
    ↓
PromptBuilder.build_decision_prompt()
    ├── 整合游戏上下文
    ├── 整合分析信息
    └── 生成决策提示词
    ↓
LLMService.chat_completion()
    ↓
DecisionMaker.parse_response()
    ├── 解析LLM响应
    ├── 提取决策内容
    └── 验证决策合法性
    ↓
返回决策结果
    ↓
GameState (记录决策)
```

## 5. 关键技术实现

### 5.1 LLM响应解析
- 使用结构化提示词要求JSON格式返回
- 解析发言内容和决策目标
- 处理异常响应

### 5.2 上下文管理
- 维护完整的游戏历史
- 限制上下文长度（避免超出token限制）
- 智能摘要历史信息

### 5.3 发言质量控制
- 验证发言是否符合角色身份
- 检查发言逻辑性
- 防止重复或无意义发言

## 6. 输出格式设计

### 6.1 游戏日志格式
```
Round 1:
----------------------
Players: 9
- Player 1 (Villager)
- Player 2 (Werewolf)
- Player 3 (Werewolf)
- Player 4 (Seer)
- Player 5 (Villager)
- Player 6 (Villager)
- Player 7 (Villager)
- Player 8 (Villager)
- Player 9 (Villager)

Night:
- Werewolf attacks Player 4.
- Seer checks Player 2 (Werewolf).

Day:
- Player 1: "我认为Player 2的行为有些可疑，他在上一轮的发言中表现得很紧张..."
- Player 2: "我不同意Player 1的观点，我觉得Player 3在隐藏什么..."
- Player 3: "Player 1太自信了，我投票给Player 1..."
- ...

Voting Results:
- Player 1: 3 votes
- Player 2: 1 vote
- Player 3: 1 vote
- Player 1 is voted off.
```

## 7. 扩展性设计

### 7.1 可扩展角色
- 支持更多角色类型（守卫、女巫等）
- 角色能力插件化

### 7.2 可配置参数
- 玩家数量
- 角色配置
- LLM模型选择
- 发言长度限制

### 7.3 游戏模式
- 标准模式
- 自定义规则模式
- 快速模式（简化发言）

## 8. 测试计划

### 8.1 单元测试
- 游戏状态管理测试
- 角色能力测试
- AI决策逻辑测试

### 8.2 集成测试
- 完整游戏流程测试
- 多轮次游戏测试
- 边界条件测试

### 8.3 性能测试
- LLM调用响应时间
- 游戏总时长
- 内存使用情况

## 9. 实现优先级

### Phase 1: 核心框架
1. 游戏状态管理
2. 基础角色系统
3. AI玩家框架
4. 简单的发言生成

### Phase 2: 完整流程
1. 夜晚/白天/投票阶段实现
2. 完整的游戏循环
3. 游戏结束判定

### Phase 3: 优化增强
1. 高质量提示词优化
2. 记忆和分析系统
3. 输出格式化优化
4. 错误处理完善

