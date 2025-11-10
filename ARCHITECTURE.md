# Panda Werewolf 项目架构与技术文档

## 📋 目录

1. [项目概述](#项目概述)
2. [项目目标](#项目目标)
3. [完成情况](#完成情况)
4. [技术架构](#技术架构)
5. [核心创新点](#核心创新点)
6. [技术难点与解决方案](#技术难点与解决方案)
7. [最能体现技术能力的点](#最能体现技术能力的点)
8. [遇到的困难与解决过程](#遇到的困难与解决过程)
9. [项目亮点总结](#项目亮点总结)

---

## 项目概述

**Panda Werewolf** 是一个基于大语言模型（LLM）的智能狼人杀游戏系统，实现了完整的12人局游戏规则（预女猎白+狼王），支持多个AI玩家同时参与，每个AI玩家具备独立的推理、决策和发言能力。

### 核心定位

- **完整的游戏规则实现**：支持标准12人局的所有游戏机制
- **智能AI玩家**：每个AI玩家能够独立分析局势、推理身份、做出决策
- **严格的信息权限控制**：确保游戏公平性，防止信息泄露
- **多模型支持**：支持多种LLM模型（千问、DeepSeek等），可灵活分配
- **完整的复盘系统**：自动生成详细的游戏复盘（JSON和文本格式）

---

## 项目目标

### 1. 核心目标

#### 1.1 完整的游戏规则实现
- ✅ 实现标准12人局（预女猎白+狼王）的所有游戏机制
- ✅ 支持夜晚阶段（狼人刀人、预言家验人、女巫用药）
- ✅ 支持白天阶段（警长竞选、发言、投票）
- ✅ 支持特殊角色技能（猎人开枪、白痴翻牌、狼王开枪）
- ✅ 支持游戏结束判定（好人胜利/狼人胜利）

#### 1.2 智能AI玩家系统
- ✅ 每个AI玩家能够独立分析局势
- ✅ 基于自己的身份进行高质量发言
- ✅ 聆听并分析其他参与者的发言
- ✅ 遵守游戏顺序和规则
- ✅ 进行推理和投票决策

#### 1.3 信息权限管理系统
- ✅ 严格的信息可见性控制
- ✅ 每个角色只能看到符合其权限的信息
- ✅ 防止信息泄露，确保游戏公平性

#### 1.4 多模型支持系统
- ✅ 支持多种LLM模型（千问、DeepSeek Chat、DeepSeek-Reasoner）
- ✅ 可以为不同玩家分配不同模型
- ✅ 实现差异化AI能力

#### 1.5 完整的复盘系统
- ✅ 自动生成详细的游戏复盘
- ✅ 支持JSON和文本格式
- ✅ 记录所有游戏事件、发言、投票等

### 2. 技术目标

#### 2.1 架构设计目标
- ✅ 模块化设计，易于扩展和维护
- ✅ 清晰的职责划分，低耦合高内聚
- ✅ 支持异步并发，提高性能
- ✅ 完整的错误处理和日志系统

#### 2.2 代码质量目标
- ✅ 代码结构清晰，注释完整
- ✅ 遵循Python最佳实践
- ✅ 支持单元测试和集成测试
- ✅ 完善的文档系统

---

## 完成情况

### ✅ 已完成功能

#### 1. 游戏规则引擎（100%）
- ✅ 完整的12人局游戏规则实现
- ✅ 夜晚阶段：狼人讨论投票、预言家验人、女巫用药
- ✅ 白天阶段：警长竞选、发言、投票
- ✅ 特殊角色技能：猎人开枪、白痴翻牌、狼王开枪
- ✅ 游戏结束判定：好人胜利/狼人胜利
- ✅ 可插拔游戏板型系统（支持自定义板型）

#### 2. 消息总线系统（100%）
- ✅ 基于发布订阅模式的消息总线
- ✅ 支持多种订阅规则（公共、阵营、角色、私有、前置位等）
- ✅ 完全解耦的信息分发机制
- ✅ 消息历史记录和查询功能

#### 3. 信息权限管理系统（100%）
- ✅ 分层信息存储（公开、阵营、角色、私有、上帝视角）
- ✅ 双重权限验证（存储时分类，查询时再次验证）
- ✅ 统一的信息管理器
- ✅ 玩家记忆系统（结构化记忆，自动处理）

#### 4. AI玩家系统（100%）
- ✅ AI玩家核心类（AIPlayer）
- ✅ 决策制定器（DecisionMaker）
- ✅ 层次化Prompt架构（v2.0深度思维框架）
- ✅ 多模型支持（千问、DeepSeek Chat、DeepSeek-Reasoner）

#### 5. Prompt系统（100%）
- ✅ 层次化Prompt架构（6层设计）
- ✅ v2.0深度思维框架（核心思维、局势感知、语言掌控、心理战术）
- ✅ 角色特定Prompt模块
- ✅ 动态Prompt生成

#### 6. 多模型支持系统（100%）
- ✅ 抽象LLM服务接口（BaseLLMService）
- ✅ 模型工厂（ModelFactory）
- ✅ 模型管理器（ModelManager）
- ✅ 支持运行时分配模型

#### 7. 复盘系统（100%）
- ✅ JSON格式复盘（结构化数据）
- ✅ 文本格式复盘（可读性强）
- ✅ 完整的事件记录
- ✅ 信息流追踪

### 📊 完成度统计

| 模块 | 完成度 | 状态 |
|------|--------|------|
| 游戏规则引擎 | 100% | ✅ 完成 |
| 消息总线系统 | 100% | ✅ 完成 |
| 信息权限管理 | 100% | ✅ 完成 |
| AI玩家系统 | 100% | ✅ 完成 |
| Prompt系统 | 100% | ✅ 完成 |
| 多模型支持 | 100% | ✅ 完成 |
| 复盘系统 | 100% | ✅ 完成 |
| **总体完成度** | **100%** | **✅ 完成** |

---

## 技术架构

### 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                      GameEngine (游戏引擎)                    │
│                    - 状态机控制                              │
│                    - 游戏流程协调                             │
└───────────────────────┬─────────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  GameState   │ │ MessageBus   │ │ InfoManager  │
│  游戏状态    │ │  消息总线     │ │  信息管理     │
└──────────────┘ └──────────────┘ └──────────────┘
        │               │               │
        └───────────────┼───────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  NightPhase  │ │  DayPhase    │ │ VotingPhase  │
│   夜晚阶段   │ │   白天阶段   │ │   投票阶段   │
└──────────────┘ └──────────────┘ └──────────────┘
        │               │               │
        └───────────────┼───────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  AIPlayer    │ │ PlayerMemory │ │ PromptBuilder│
│  AI玩家      │ │  玩家记忆     │ │  Prompt构建  │
└──────────────┘ └──────────────┘ └──────────────┘
        │               │               │
        └───────────────┼───────────────┘
                        │
                        ▼
                ┌──────────────┐
                │  LLM Service  │
                │  模型服务     │
                └──────────────┘
```

### 分层架构

#### 1. 控制层（Control Layer）
- **GameEngine**：游戏引擎，负责整体流程控制
- **Phase Modules**：各阶段模块（夜晚、白天、投票等）

#### 2. 状态层（State Layer）
- **GameState**：游戏状态管理
- **Player**：玩家模型
- **Role**：角色定义

#### 3. 信息层（Information Layer）
- **MessageBus**：消息总线（发布订阅模式）
- **GameInfoManager**：信息管理器
- **PlayerMemory**：玩家记忆系统

#### 4. AI层（AI Layer）
- **AIPlayer**：AI玩家封装
- **PromptBuilder**：Prompt构建器
- **DecisionMaker**：决策制定器

#### 5. 服务层（Service Layer）
- **LLMService**：LLM服务封装
- **ModelManager**：模型管理器
- **ModelFactory**：模型工厂

---

## 核心创新点

### 1. 消息总线系统（发布订阅模式）

#### 创新点
- **完全解耦**：信息发布者和接收者完全解耦，通过消息总线通信
- **规则驱动**：通过订阅规则自动过滤，无需手动判断权限
- **可扩展性**：易于添加新的消息类型和订阅规则
- **历史记录**：所有消息自动存储，支持查询和复盘

#### 实现细节

```python
# 消息格式
@dataclass
class Message:
    message_id: str
    message_type: MessageType
    round_number: int
    phase: str
    content: Dict[str, Any]
    visibility_rules: Dict[str, Any]
    source: str
    priority: MessagePriority

# 订阅规则类型
- PublicMessageRule：公共消息（所有人可见）
- TeamMessageRule：阵营消息（特定阵营可见）
- RoleMessageRule：角色消息（特定角色可见）
- PrivateMessageRule：私有消息（特定玩家可见）
- BeforePositionRule：前置位信息（只能看到自己位置之前的发言）
- CompositeRule：组合规则（AND/OR逻辑）
```

#### 优势
1. **解耦**：发送端和接收端完全解耦，易于维护和扩展
2. **标准化**：统一的消息格式，确保信息传递的一致性
3. **灵活性**：灵活的订阅规则，支持复杂的过滤需求
4. **正确性**：通过订阅规则自动过滤，确保信息交流的正确性

### 2. 信息权限管理系统

#### 创新点
- **分层存储**：信息按可见性分类存储，查询效率高
- **双重验证**：存储时分类，查询时再次验证
- **统一管理**：所有信息通过InfoManager统一管理

#### 实现细节

```python
# 信息可见性级别
class InfoVisibility(Enum):
    PUBLIC = "public"                    # 所有人可见
    TEAM_WEREWOLF = "team_werewolf"     # 狼人阵营可见
    TEAM_GOOD = "team_good"             # 好人阵营可见
    ROLE_SPECIFIC = "role_specific"     # 特定角色可见
    PRIVATE = "private"                 # 仅个人可见
    GOD_ONLY = "god_only"               # 仅上帝视角

# 分层存储
info_storage = {
    "public": [],           # 公开信息
    "team_werewolf": [],    # 狼人阵营信息
    "team_good": [],       # 好人阵营信息
    "role_specific": [],    # 角色专属信息
    "private": [],         # 私有信息
    "god_only": []         # 上帝视角信息
}
```

#### 优势
1. **安全性**：双重验证确保信息不泄露
2. **效率**：分层存储提高查询效率
3. **可维护性**：统一管理，易于维护和扩展

### 3. 玩家记忆系统

#### 创新点
- **结构化记忆**：记忆按类型分类存储（观察、分析、策略等）
- **自动处理**：新信息自动分类和整理
- **智能摘要**：支持生成记忆摘要，用于Prompt

#### 实现细节

```python
memory = {
    # 基础信息
    "events": [],              # 事件时间线
    "last_pull_timestamp": 0,  # 上次拉取时间
    
    # 观察和记录
    "observations": [],        # 观察记录
    "role_claims": {},         # 身份声明记录
    "voting_history": [],     # 投票历史
    "speech_history": [],     # 发言历史
    
    # 分析和推理
    "suspicions": {},          # 怀疑列表
    "trust": {},              # 信任列表
    "team_analysis": {},       # 阵营分析
    
    # 特殊信息
    "skill_results": [],      # 技能使用结果
    "private_info": [],       # 私有信息
    
    # 策略和计划
    "strategy": {},           # 当前策略
    "targets": {},           # 目标列表
}
```

#### 优势
1. **结构化**：记忆按类型分类，易于查询和分析
2. **自动化**：自动处理新信息，减少手动操作
3. **智能性**：支持生成摘要，提高AI推理效率

### 4. 层次化Prompt架构

#### 创新点
- **层次化设计**：从元理解到具体策略，逐层深入
- **框架化思维**：提供思考框架而非具体指令
- **角色特定**：每个角色有专门的策略模块

#### 架构层次

```
Level 0: 元理解层（Meta Understanding）
  └─ 让AI理解"这是一个什么样的游戏"

Level 1: 游戏规则层（Game Rules）
  └─ 让AI理解基本的游戏机制

Level 2: 信息逻辑层（Information Logic）
  └─ 让AI理解"如何从信息中推理"

Level 3: 位置逻辑层（Position Logic）
  └─ 让AI理解发言顺序的重要性

Level 4: 决策框架层（Decision Framework）
  └─ 提供思考模板

Level 5: 角色特定层（Role-Specific）
  └─ 每个角色的特定知识

Level 6: 动态分析层（Dynamic Analysis）
  └─ 当前情况分析
```

#### v2.0 深度思维框架

整合了多个思维模块：

1. **CoreThinkingFramework**：核心思维循环
   - 身份认知
   - 目标设定
   - 威胁分析
   - 策略选择

2. **SituationAwareness**：局势感知
   - 轮次分析
   - 人数对比
   - 关键信息
   - 风险评估

3. **LanguageMastery**：语言掌控
   - 专业术语
   - 发言风格
   - 信息控制

4. **PsychologicalWarfare**：心理战术
   - 误导技巧
   - 信任建立
   - 压力施放

#### 设计哲学

> **授人以渔，而非授人以鱼**

- ❌ 不是告诉AI"应该怎么做"
- ✅ 而是让AI理解游戏，独立思考判断

- ❌ 不是列举"策略1、2、3"
- ✅ 而是提供"思考框架：威胁分析 → 选择评估 → 独立判断"

### 5. 多模型支持系统

#### 创新点
- **灵活分配**：可以为不同玩家分配不同模型
- **差异化能力**：关键角色可以使用推理模型
- **统一接口**：所有模型通过统一接口调用

#### 实现细节

```python
# 抽象接口
class BaseLLMService(ABC):
    @abstractmethod
    async def generate_text(self, messages, **kwargs):
        pass

# 模型工厂
def create_model_client(provider: str, **kwargs) -> BaseLLMService:
    if provider == "qianwen":
        return create_qianwen_client(**kwargs)
    elif provider == "deepseek":
        return create_deepseek_client(**kwargs)
    elif provider == "deepseek-reasoner":
        return create_deepseek_reasoner_client(**kwargs)

# 模型管理器
class ModelManager:
    def assign_model_to_player(self, player_id: int, model_key: str):
        """为玩家分配模型"""
        
    def get_model_for_player(self, player_id: int) -> BaseLLMService:
        """获取玩家的模型服务"""
```

#### 使用场景

```python
# 为关键角色分配推理模型
model_manager.assign_model_to_player(1, "deepseek_reasoner")  # 预言家
model_manager.assign_model_to_player(3, "deepseek_reasoner")  # 女巫

# 其他玩家使用对话模型
for i in [2, 4, 5, 6, 7, 8, 9, 10, 11, 12]:
    model_manager.assign_model_to_player(i, "deepseek_chat")
```

---

## 技术难点与解决方案

### 难点1：信息权限控制

#### 问题描述
狼人杀游戏的核心是信息不对称，每个角色只能看到符合其权限的信息。如何确保信息不泄露？

#### 解决方案

**1. 双重权限验证**
- 信息存储时按可见性分类
- 信息查询时再次验证权限

**2. 消息总线 + 订阅规则**
- 通过订阅规则自动过滤
- 发布者无需关心接收者

**3. 信息管理器统一管理**
- 所有信息通过InfoManager添加
- 统一权限验证逻辑

#### 实现细节

```python
# 添加信息时指定可见性
info = GameInfo(
    info_type="seer_result",
    visibility=InfoVisibility.ROLE_SPECIFIC,
    allowed_roles=["预言家"],
    content={"target_id": 3, "result": "狼人"}
)
info_manager.add_info(info)

# 查询时自动过滤
visible_info = info_manager.get_visible_info(player)
# 只有预言家能看到seer_result类型的信息
```

### 难点2：发言顺序与信息可见性

#### 问题描述
在狼人杀中，前置位玩家只能看到之前的发言，后置位可以看到所有前置位发言。如何实现这个规则？

#### 解决方案

**BeforePositionRule**：前置位信息规则

```python
class BeforePositionRule(SubscriptionRule):
    def __init__(self, player_position: int, all_players: List[Player]):
        self.player_position = player_position
    
    def matches(self, message: Message, subscriber: Player) -> bool:
        # 只对发言消息应用前置位规则
        if message.message_type != MessageType.SPEECH:
            return True
        
        # 只能看到自己位置之前的发言
        speech_order = message.content.get("speech_order")
        return speech_order < self.player_position
```

#### 工作流程

```
1. 玩家1发言（speech_order=1）
   → 发布消息，speech_order=1
   
2. 玩家2订阅（player_position=2）
   → BeforePositionRule检查：1 < 2 ✓
   → 玩家2可以接收玩家1的发言
   
3. 玩家1订阅（player_position=1）
   → BeforePositionRule检查：1 < 1 ✗
   → 玩家1不能接收自己的发言（已发言）
```

### 难点3：异步AI调用与并发控制

#### 问题描述
12个AI玩家需要同时调用LLM，如何管理并发请求？

#### 解决方案

**1. 异步编程**
- 使用`async/await`实现异步调用
- 支持并发AI请求

**2. API Key轮询**
- 为每个玩家分配不同的API Key
- 避免单Key限流

**3. 错误处理与重试**
- 网络错误自动重试
- 超时处理

#### 实现示例

```python
async def execute_night_phase(self):
    # 并发执行多个AI调用
    tasks = []
    
    # 狼人讨论
    for werewolf in werewolves:
        task = ai_player.make_werewolf_discussion(game_state)
        tasks.append(task)
    
    # 预言家验人
    if seer:
        task = seer_ai.make_check(game_state)
        tasks.append(task)
    
    # 并发执行
    results = await asyncio.gather(*tasks)
    return results
```

### 难点4：Prompt长度与Token限制

#### 问题描述
游戏进行多轮后，历史信息会非常长，如何控制Prompt长度？

#### 解决方案

**1. 记忆摘要**
- 对历史信息进行摘要
- 只保留关键信息

**2. 分层信息**
- 基础信息（当前轮次）
- 摘要信息（历史轮次）
- 关键事件（重要节点）

**3. 智能过滤**
- 根据角色过滤无关信息
- 只保留对当前决策有用的信息

#### 实现示例

```python
def get_memory_summary(self) -> str:
    """获取记忆摘要"""
    summary = []
    
    # 当前轮次信息（完整）
    current_round_info = self.get_current_round_info()
    summary.append(f"当前轮次：{current_round_info}")
    
    # 历史轮次摘要
    history_summary = self.get_history_summary()
    summary.append(f"历史摘要：{history_summary}")
    
    # 关键事件
    key_events = self.get_key_events()
    summary.append(f"关键事件：{key_events}")
    
    return "\n".join(summary)
```

### 难点5：游戏状态一致性

#### 问题描述
多个模块同时操作游戏状态，如何保证状态一致性？

#### 解决方案

**1. 单一状态源**
- GameState是唯一的状态源
- 所有状态修改通过GameState

**2. 事件驱动**
- 状态变更通过事件通知
- 其他模块订阅状态变更事件

**3. 阶段隔离**
- 每个阶段独立执行
- 阶段之间通过明确的状态转换

#### 实现示例

```python
class GameState:
    def kill_player(self, player_id: int):
        """淘汰玩家"""
        player = self.get_player(player_id)
        player.alive = False
        
        # 发布事件
        event = GameEvent(
            event_type="death",
            player_id=player_id,
            content={"reason": "voted_out"}
        )
        self.add_event(event)
        
        # 通知消息总线
        message_bus.publish(create_death_message(event))
```

---

## 最能体现技术能力的点

### 1. 消息总线系统（发布订阅模式）

#### 技术能力体现
- **架构设计能力**：采用发布订阅模式，实现完全解耦
- **规则引擎设计**：设计灵活的订阅规则系统，支持复杂过滤需求
- **可扩展性设计**：易于添加新的消息类型和订阅规则

#### 技术细节
- 实现了多种订阅规则类型（公共、阵营、角色、私有、前置位等）
- 支持组合规则（AND/OR逻辑）
- 纯拉取模式，内存占用更少，实现更简单

### 2. 信息权限管理系统

#### 技术能力体现
- **安全设计能力**：双重权限验证，确保信息不泄露
- **数据结构设计**：分层存储，提高查询效率
- **系统设计能力**：统一管理，易于维护和扩展

#### 技术细节
- 实现了6种信息可见性级别
- 支持按玩家、按轮次、按类型索引
- 自动权限验证和过滤

### 3. 层次化Prompt架构

#### 技术能力体现
- **系统设计能力**：6层架构设计，从元理解到具体策略
- **AI工程能力**：理解AI推理过程，设计有效的Prompt框架
- **抽象能力**：将复杂的游戏逻辑抽象为可复用的思维框架

#### 技术细节
- v2.0深度思维框架（核心思维、局势感知、语言掌控、心理战术）
- 角色特定Prompt模块
- 动态Prompt生成

### 4. 异步并发控制

#### 技术能力体现
- **并发编程能力**：使用async/await实现异步并发
- **资源管理能力**：API Key轮询，避免限流
- **错误处理能力**：完善的错误处理和重试机制

#### 技术细节
- 支持12个AI玩家同时调用LLM
- 自动API Key轮询
- 网络错误自动重试

### 5. 多模型支持系统

#### 技术能力体现
- **抽象设计能力**：设计统一的LLM服务接口
- **工厂模式应用**：使用工厂模式创建不同的模型服务
- **灵活配置能力**：支持运行时分配模型

#### 技术细节
- 抽象基类BaseLLMService
- 模型工厂ModelFactory
- 模型管理器ModelManager

---

## 遇到的困难与解决过程

### 困难1：信息泄露问题

#### 问题描述
- 女巫能看到所有信息（包括预言家验人结果）
- 预言家不知道自己的验人结果
- 信息混乱，游戏不公平

#### 解决过程

**阶段1：发现问题**
- 通过游戏复盘发现信息泄露
- 分析代码，找出问题根源

**阶段2：设计解决方案**
- 设计信息权限管理系统
- 实现分层信息存储
- 实现双重权限验证

**阶段3：实现和测试**
- 实现InfoPermission、GameInfoManager、GodRole、PlayerMemory
- 集成到游戏引擎
- 测试验证信息权限控制

**最终结果**
- ✅ 每个角色只能看到符合权限的信息
- ✅ 预言家看验人结果，女巫看刀口，狼人看讨论
- ✅ 信息流完整准确

### 困难2：警上发言信息缺失

#### 问题描述
- 4号在警上发言时跳预言家并报10号金水
- 6号在白天发言时说"预言家还没跳出来"
- 警上发言没有被其他玩家接收

#### 解决过程

**阶段1：发现问题**
- 通过游戏复盘发现信息缺失
- 分析代码，找出问题根源（警上发言没有通过GodRole分发）

**阶段2：修复问题**
- 在SheriffPhase中，每次警上发言后调用`info_manager.god_role.announce_speech()`
- 所有玩家实时拉取最新信息

**最终结果**
- ✅ 警上发言信息正确分发
- ✅ 所有玩家能接收到警上发言

### 困难3：AI决策不合理

#### 问题描述
- 4号跳预言家并报10号金水，但10号不投给4号
- 大多数人投给普通村民而不是预言家
- 狼人不对跳预言家

#### 解决过程

**阶段1：分析问题**
- 发现Prompt过于简单，缺乏关键信息
- 发现Prompt是指令式的，限制了AI的思考能力

**阶段2：重新设计Prompt**
- 从"指令式"改为"思考导向式"
- 提供思考框架而非具体指令
- 让AI理解"为什么"而非"怎么做"

**阶段3：实现层次化Prompt架构**
- 设计6层Prompt架构
- 实现v2.0深度思维框架
- 提供角色特定Prompt模块

**最终结果**
- ✅ AI能够独立分析和推理
- ✅ 决策更加合理和灵活
- ✅ 更像真人玩家

### 困难4：Prompt设计问题

#### 问题描述
- 发现一个bug就加一条规则
- Prompt变得越来越长、越来越碎片化
- 像在打补丁而不是建立系统

#### 解决过程

**阶段1：发现问题**
- 意识到Prompt设计存在问题
- 分析问题根源（缺乏系统化设计）

**阶段2：重新设计**
- 设计层次化Prompt架构
- 从"打补丁"改为"建立系统"
- 提供思考框架而非具体指令

**阶段3：实现v2.0深度思维框架**
- 实现CoreThinkingFramework
- 实现SituationAwareness
- 实现LanguageMastery
- 实现PsychologicalWarfare

**最终结果**
- ✅ Prompt架构清晰，易于维护
- ✅ AI能够独立思考和分析
- ✅ 一次性解决所有类似问题

### 困难5：发言顺序与信息可见性

#### 问题描述
- 前置位玩家只能看到之前的发言
- 后置位可以看到所有前置位发言
- 如何实现这个规则？

#### 解决过程

**阶段1：分析需求**
- 理解发言顺序规则
- 分析如何实现前置位信息过滤

**阶段2：设计解决方案**
- 设计BeforePositionRule订阅规则
- 在发言时动态添加前置位规则

**阶段3：实现和测试**
- 实现BeforePositionRule
- 集成到消息总线系统
- 测试验证前置位信息过滤

**最终结果**
- ✅ 前置位信息过滤正确实现
- ✅ 发言顺序规则正确执行

---

## 项目亮点总结

### 1. 架构设计亮点

- **消息总线系统**：采用发布订阅模式，实现完全解耦
- **信息权限管理**：双重验证，分层存储，确保信息不泄露
- **层次化Prompt架构**：6层设计，从元理解到具体策略
- **多模型支持**：灵活分配，统一接口

### 2. 技术实现亮点

- **异步并发控制**：支持12个AI玩家同时调用LLM
- **规则引擎设计**：灵活的订阅规则系统
- **记忆系统**：结构化记忆，自动处理
- **复盘系统**：完整的游戏复盘记录

### 3. 创新点总结

1. **消息总线系统**：发布订阅模式，完全解耦
2. **信息权限管理**：双重验证，分层存储
3. **玩家记忆系统**：结构化记忆，自动处理
4. **层次化Prompt架构**：授人以渔，而非授人以鱼
5. **多模型支持**：灵活分配，差异化能力

### 4. 技术能力体现

- **架构设计能力**：消息总线、信息权限管理、层次化Prompt
- **系统设计能力**：统一管理、可扩展性设计
- **并发编程能力**：异步并发控制
- **AI工程能力**：理解AI推理过程，设计有效的Prompt框架
- **抽象能力**：将复杂的游戏逻辑抽象为可复用的思维框架

### 5. 项目价值

- **完整性**：实现了完整的12人局游戏规则
- **智能性**：AI玩家能够独立推理和决策
- **公平性**：严格的信息权限控制，确保游戏公平
- **可扩展性**：易于添加新角色、新模型、新功能
- **可维护性**：清晰的架构设计，易于维护和扩展

---

## 总结

Panda Werewolf 项目在以下方面具有突出的技术能力：

1. **架构设计能力**：消息总线系统、信息权限管理、层次化Prompt架构
2. **系统设计能力**：统一管理、可扩展性设计、规则引擎设计
3. **并发编程能力**：异步并发控制、资源管理
4. **AI工程能力**：理解AI推理过程，设计有效的Prompt框架
5. **抽象能力**：将复杂的游戏逻辑抽象为可复用的思维框架

这些设计使得项目不仅实现了完整的游戏功能，还具备了良好的扩展性和可维护性，是一个高质量的技术项目。

---

**文档版本**：v2.0  
**最后更新**：2025-11-11  
**作者**：Panda Werewolf Team

