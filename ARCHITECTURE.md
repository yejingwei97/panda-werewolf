# Panda Werewolf 项目架构设计文档

## 📋 目录

1. [项目概述](#项目概述)
2. [整体架构设计](#整体架构设计)
3. [核心模块详解](#核心模块详解)
4. [技术难点与解决方案](#技术难点与解决方案)
5. [创新设计亮点](#创新设计亮点)
6. [技术栈与依赖](#技术栈与依赖)
7. [扩展性设计](#扩展性设计)

---

## 项目概述

### 项目定位

Panda Werewolf 是一个基于大语言模型（LLM）的智能狼人杀游戏系统，实现了完整的12人局游戏规则，支持多个AI玩家同时参与，每个AI玩家具备独立的推理、决策和发言能力。

### 核心目标

1. **完整的游戏规则实现**：支持标准12人局（预女猎白+狼王）的所有游戏机制
2. **智能AI玩家**：每个AI玩家能够独立分析局势、推理身份、做出决策
3. **信息权限控制**：严格的信息可见性管理，确保游戏公平性
4. **多模型支持**：支持多种LLM模型（千问、DeepSeek等），可灵活分配
5. **完整的复盘系统**：自动生成详细的游戏复盘（JSON和文本格式）

---

## 整体架构设计

### 架构图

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

## 核心模块详解

### 1. 游戏引擎（GameEngine）

#### 职责
- 游戏流程的状态机控制
- 协调各个阶段模块
- 管理游戏生命周期

#### 核心流程

```python
async def run_game(self):
    # 1. 初始化
    self.initialize_game()
    
    # 2. 游戏循环
    while not game_end:
        # 2.1 夜晚阶段
        night_results = await night_phase.execute()
        
        # 2.2 白天阶段
        speeches = await day_phase.execute()
        
        # 2.3 投票阶段
        voting_result = await voting_phase.execute()
        
        # 2.4 检查游戏结束
        if game_end_checker.check():
            break
    
    # 3. 保存复盘
    self.replay_saver.save_replay()
```

#### 设计亮点
- **状态机模式**：清晰的状态转换逻辑
- **异步执行**：支持并发AI调用
- **模块化设计**：各阶段独立，易于扩展

---

### 2. 消息总线系统（MessageBus）

#### 设计理念

采用**发布订阅（Pub/Sub）模式**，实现信息生产、存储、接收的深度解耦。

#### 核心组件

##### 2.1 消息格式（Message）

```python
@dataclass
class Message:
    message_id: str                    # 唯一标识
    message_type: MessageType          # 消息类型
    round_number: int                  # 轮次
    phase: str                         # 阶段
    content: Dict[str, Any]            # 消息内容
    visibility_rules: Dict[str, Any]  # 可见性规则
    source: str                        # 来源
    priority: MessagePriority          # 优先级
```

##### 2.2 订阅规则（SubscriptionRule）

支持多种订阅规则类型：

- **PublicMessageRule**：公共消息（所有人可见）
- **TeamMessageRule**：阵营消息（特定阵营可见）
- **RoleMessageRule**：角色消息（特定角色可见）
- **PrivateMessageRule**：私有消息（特定玩家可见）
- **BeforePositionRule**：前置位信息（只能看到自己位置之前的发言）
- **CompositeRule**：组合规则（AND/OR逻辑）

##### 2.3 消息总线（MessageBus）

```python
class MessageBus:
    def publish(self, message: Message) -> List[str]:
        """发布消息，自动分发给匹配的订阅者"""
        
    def subscribe(self, subscriber: Subscriber) -> str:
        """注册订阅者"""
        
    def get_messages_for_player(self, player: Player) -> List[Message]:
        """获取玩家应该接收的消息"""
```

#### 工作流程

```
1. 信息发布
   GodRole.announce_death() 
   → MessageBus.publish(message)
   
2. 自动分发
   MessageBus 检查所有订阅者
   → 匹配订阅规则
   → 分发给符合条件的订阅者
   
3. 信息接收
   PlayerMemory.pull_latest_info()
   → MessageBus.get_messages_for_player()
   → 返回可见消息列表
```

#### 创新点

1. **完全解耦**：信息发布者和接收者完全解耦，通过消息总线通信
2. **规则驱动**：通过订阅规则自动过滤，无需手动判断权限
3. **可扩展性**：易于添加新的消息类型和订阅规则
4. **历史记录**：所有消息自动存储，支持查询和复盘

---

### 3. 信息权限管理系统

#### 设计目标

确保每个玩家只能看到符合其角色权限的信息，防止信息泄露。

#### 核心组件

##### 3.1 信息可见性级别（InfoVisibility）

```python
class InfoVisibility(Enum):
    PUBLIC = "public"                    # 所有人可见
    TEAM_WEREWOLF = "team_werewolf"     # 狼人阵营可见
    TEAM_GOOD = "team_good"             # 好人阵营可见
    ROLE_SPECIFIC = "role_specific"     # 特定角色可见
    PRIVATE = "private"                 # 仅个人可见
    GOD_ONLY = "god_only"               # 仅上帝视角
```

##### 3.2 信息管理器（GameInfoManager）

```python
class GameInfoManager:
    def add_info(self, info: GameInfo):
        """添加信息到对应的存储层"""
        
    def get_visible_info(self, player: Player) -> List[GameInfo]:
        """获取玩家可见的信息（根据权限过滤）"""
        
    def query_info(self, player: Player, query_params: Dict) -> List[GameInfo]:
        """查询特定条件的信息"""
```

##### 3.3 权限验证器（InfoPermission）

```python
class InfoPermission:
    @staticmethod
    def can_access(player: Player, info: GameInfo) -> bool:
        """检查玩家是否有权限访问某信息"""
        
    @staticmethod
    def filter_info_list(player: Player, info_list: List[GameInfo]) -> List[GameInfo]:
        """过滤信息列表，只返回玩家有权限访问的信息"""
```

#### 信息分类存储

信息按可见性分类存储：

```python
info_storage = {
    "public": [],           # 公开信息
    "team_werewolf": [],    # 狼人阵营信息
    "team_good": [],        # 好人阵营信息
    "role_specific": [],    # 角色专属信息
    "private": [],          # 私有信息
    "god_only": []          # 上帝视角信息
}
```

#### 典型场景

**场景1：预言家验人**
```python
# 只有预言家能看到验人结果
info = GameInfo(
    info_type="seer_result",
    visibility=InfoVisibility.ROLE_SPECIFIC,
    allowed_roles=["预言家"],
    content={"target_id": 3, "result": "狼人"}
)
```

**场景2：女巫看刀口**
```python
# 只有女巫能看到刀口信息
info = GameInfo(
    info_type="witch_death_info",
    visibility=InfoVisibility.ROLE_SPECIFIC,
    allowed_roles=["女巫"],
    content={"target_id": 5, "attacked": True}
)
```

**场景3：狼人讨论**
```python
# 只有狼人能看到讨论内容
info = GameInfo(
    info_type="werewolf_discussion",
    visibility=InfoVisibility.TEAM_WEREWOLF,
    content={"speaker": 2, "content": "建议刀5号"}
)
```

---

### 4. 玩家记忆系统（PlayerMemory）

#### 设计目标

为每个玩家维护独立的信息记忆库，支持AI推理使用。

#### 记忆结构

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

#### 核心方法

```python
class PlayerMemory:
    def pull_latest_info(self) -> List[GameInfo]:
        """从消息总线拉取最新可见信息"""
        
    def _process_new_info(self, new_info: List[GameInfo]):
        """自动分类和整理信息"""
        
    def get_memory_summary(self) -> str:
        """获取记忆摘要（用于Prompt）"""
        
    def update_suspicion(self, player_id: int, reason: str):
        """更新怀疑列表"""
```

#### 信息处理流程

```
1. 拉取信息
   PlayerMemory.pull_latest_info()
   → 从MessageBus获取新消息
   
2. 分类处理
   _process_new_info()
   → 自动分类到不同记忆类别
   → 更新怀疑/信任列表
   
3. 生成摘要
   get_memory_summary()
   → 整合记忆内容
   → 用于AI推理
```

---

### 5. Prompt架构设计

#### 设计哲学

> **授人以渔，而非授人以鱼**

不是告诉AI"应该怎么做"，而是让AI理解游戏，独立思考判断。

#### 层次化架构

##### Level 0: 元理解层（Meta Understanding）
让AI理解"这是一个什么样的游戏"

```
你在玩狼人杀，这是一个：
- 信息不对称的推理游戏
- 阵营对抗游戏（好人 vs 狼人）
- 需要通过分析、推理、判断来找出对手
- 每个决策都影响胜负
```

##### Level 1: 游戏规则层（Game Rules）
让AI理解基本的游戏机制

```
胜利条件：
- 好人：淘汰所有狼人
- 狼人：数量 >= 好人数量

核心角色：
- 预言家：每晚验证一个人的身份
- 女巫：有解药（救人）和毒药（杀人）
- 狼人：知道所有队友，夜晚协商刀人
```

##### Level 2: 信息逻辑层（Information Logic）
让AI理解"如何从信息中推理"

```
信息类型：
1. 确定信息（你100%知道的）
   - 你自己的身份和阵营
   - 你的技能使用结果
   
2. 推理信息（需要分析判断的）
   - 其他人的身份声称
   - 投票行为
   - 发言逻辑
```

##### Level 3: 位置逻辑层（Position Logic）
让AI理解发言顺序的重要性

```
发言顺序规则：
- 前置位：只能看到之前的发言
- 后置位：可以看到所有前置位发言
- 需要根据位置调整策略
```

##### Level 4: 决策框架层（Decision Framework）
提供思考模板

```
当你面对X情况时，你应该思考：
1. 这个情况对我的阵营意味着什么？
2. 我有哪些选择？
3. 每个选择的风险和收益是什么？
4. 综合分析，哪个选择最有利？
```

##### Level 5: 角色特定层（Role-Specific）
每个角色的特定知识

```
预言家策略：
- 首夜验人：优先验发言位置靠前的玩家
- 警上跳：根据场上情况决定是否跳
- 报验人：根据局势决定报金水还是查杀
```

##### Level 6: 动态分析层（Dynamic Analysis）
当前情况分析

```
当前局势：
- 轮次：第2轮
- 存活：8人（5好人，3狼人）
- 关键信息：3号报5号金水
- 需要分析：3号是否真预言家？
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

#### Prompt构建流程

```python
def build_speech_prompt(player, game_state, speech_order):
    # 1. 获取基础prompt
    base_prompt = CommonPrompts.build_speech_prompt(...)
    
    # 2. 构建思维框架
    thinking_framework = CoreThinkingFramework.build_complete_framework(...)
    situation = SituationAwareness.get_complete_awareness(...)
    language_guide = LanguageMastery.get_complete_language_guide(...)
    role_strategy = get_role_strategy(...)
    psychology = PsychologicalWarfare.get_complete_psychology_tactics(...)
    
    # 3. 整合成完整prompt
    enhanced_prompt = f"""
    {thinking_framework}
    {situation}
    {language_guide}
    {role_strategy}
    {psychology}
    {base_prompt}
    """
    
    return enhanced_prompt
```

---

### 6. 多模型支持系统

#### 设计目标

支持多种LLM模型，可以为不同玩家分配不同模型，实现差异化AI能力。

#### 核心组件

##### 6.1 模型工厂（ModelFactory）

```python
def create_model_client(provider: str, **kwargs) -> BaseLLMService:
    """通用的模型客户端创建函数"""
    
    if provider == "qianwen":
        return create_qianwen_client(**kwargs)
    elif provider == "deepseek":
        return create_deepseek_client(**kwargs)
    elif provider == "deepseek-reasoner":
        return create_deepseek_reasoner_client(**kwargs)
```

##### 6.2 模型管理器（ModelManager）

```python
class ModelManager:
    def auto_assign_models(self, player_ids: List[int]):
        """自动分配模型（轮询分配）"""
        
    def assign_model_to_player(self, player_id: int, model_key: str):
        """手动为玩家分配模型"""
        
    def get_model_for_player(self, player_id: int) -> BaseLLMService:
        """获取玩家的模型服务"""
```

##### 6.3 支持的模型

| 模型 | 提供商 | 特点 | 适用场景 |
|------|--------|------|----------|
| qwen-plus | 阿里云 | 通用对话 | 普通玩家 |
| deepseek-chat | DeepSeek | 快速响应 | 普通玩家 |
| deepseek-reasoner | DeepSeek | 深度推理 | 关键角色（预言家、女巫） |

#### 使用示例

```python
# 自动分配（轮询）
model_manager.auto_assign_models([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])

# 手动分配（为关键角色分配推理模型）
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

1. **双重权限验证**
   - 信息存储时按可见性分类
   - 信息查询时再次验证权限

2. **消息总线 + 订阅规则**
   - 通过订阅规则自动过滤
   - 发布者无需关心接收者

3. **信息管理器统一管理**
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

---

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

---

### 难点3：异步AI调用与并发控制

#### 问题描述

12个AI玩家需要同时调用LLM，如何管理并发请求？

#### 解决方案

1. **异步编程**
   - 使用`async/await`实现异步调用
   - 支持并发AI请求

2. **API Key轮询**
   - 为每个玩家分配不同的API Key
   - 避免单Key限流

3. **错误处理与重试**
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

---

### 难点4：Prompt长度与Token限制

#### 问题描述

游戏进行多轮后，历史信息会非常长，如何控制Prompt长度？

#### 解决方案

1. **记忆摘要**
   - 对历史信息进行摘要
   - 只保留关键信息

2. **分层信息**
   - 基础信息（当前轮次）
   - 摘要信息（历史轮次）
   - 关键事件（重要节点）

3. **智能过滤**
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

---

### 难点5：游戏状态一致性

#### 问题描述

多个模块同时操作游戏状态，如何保证状态一致性？

#### 解决方案

1. **单一状态源**
   - GameState是唯一的状态源
   - 所有状态修改通过GameState

2. **事件驱动**
   - 状态变更通过事件通知
   - 其他模块订阅状态变更事件

3. **阶段隔离**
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

## 创新设计亮点

### 1. 消息总线系统（发布订阅模式）

#### 创新点

- **完全解耦**：信息发布者和接收者完全解耦
- **规则驱动**：通过订阅规则自动过滤，无需手动判断
- **可扩展性**：易于添加新的消息类型和订阅规则
- **历史记录**：所有消息自动存储，支持查询和复盘

#### 与传统方案对比

**传统方案**：
```python
# 需要手动判断权限
if player.role.name == "预言家":
    info_manager.add_seer_result(player, result)
    
# 需要手动分发
for player in players:
    if player.role.name == "预言家":
        player.receive_seer_result(result)
```

**消息总线方案**：
```python
# 发布消息，自动分发
message = create_message(
    message_type=MessageType.SEER_RESULT,
    visibility="role",
    allowed_roles=["预言家"],
    content={"result": result}
)
message_bus.publish(message)  # 自动分发给预言家
```

---

### 2. 信息权限管理系统

#### 创新点

- **分层存储**：信息按可见性分类存储，查询效率高
- **双重验证**：存储时分类，查询时再次验证
- **统一管理**：所有信息通过InfoManager统一管理

#### 典型场景

```python
# 预言家验人结果：只有预言家能看到
info = GameInfo(
    info_type="seer_result",
    visibility=InfoVisibility.ROLE_SPECIFIC,
    allowed_roles=["预言家"]
)

# 女巫看刀口：只有女巫能看到
info = GameInfo(
    info_type="witch_death_info",
    visibility=InfoVisibility.ROLE_SPECIFIC,
    allowed_roles=["女巫"]
)

# 狼人讨论：只有狼人能看到
info = GameInfo(
    info_type="werewolf_discussion",
    visibility=InfoVisibility.TEAM_WEREWOLF
)
```

---

### 3. 玩家记忆系统

#### 创新点

- **结构化记忆**：记忆按类型分类存储（观察、分析、策略等）
- **自动处理**：新信息自动分类和整理
- **智能摘要**：支持生成记忆摘要，用于Prompt

#### 记忆结构

```python
memory = {
    "events": [],              # 事件时间线
    "observations": [],        # 观察记录
    "suspicions": {},          # 怀疑列表
    "trust": {},              # 信任列表
    "team_analysis": {},       # 阵营分析
    "strategy": {},           # 当前策略
}
```

---

### 4. 层次化Prompt架构

#### 创新点

- **层次化设计**：从元理解到具体策略，逐层深入
- **框架化思维**：提供思考框架而非具体指令
- **角色特定**：每个角色有专门的策略模块

#### 与传统方案对比

**传统方案**：
```
"如果你是预言家，你应该：
1. 首夜验人
2. 警上跳
3. 报验人结果
4. 带队投票"
```

**层次化方案**：
```
Level 0: 元理解（这是什么游戏）
Level 1: 游戏规则（胜利条件、角色能力）
Level 2: 信息逻辑（如何从信息推理）
Level 3: 位置逻辑（发言顺序的重要性）
Level 4: 决策框架（如何做决策）
Level 5: 角色特定（预言家策略）
Level 6: 动态分析（当前局势）
```

---

### 5. 多模型支持系统

#### 创新点

- **灵活分配**：可以为不同玩家分配不同模型
- **差异化能力**：关键角色可以使用推理模型
- **统一接口**：所有模型通过统一接口调用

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

### 6. 完整的复盘系统

#### 创新点

- **双格式输出**：JSON格式（结构化）和文本格式（可读）
- **完整记录**：记录所有游戏事件、发言、投票等
- **信息流追踪**：记录信息分发过程，便于分析

#### 复盘内容

```json
{
    "game_info": {
        "rounds": 3,
        "winner": "好人",
        "players": [...]
    },
    "events": [
        {
            "round": 1,
            "phase": "night",
            "type": "werewolf_attack",
            "target": 5
        },
        ...
    ],
    "speeches": [...],
    "votes": [...],
    "info_flow": {
        "messages": [...],
        "player_memories": {...}
    }
}
```

---

## 技术栈与依赖

### 核心技术

- **Python 3.8+**：主要编程语言
- **asyncio**：异步编程支持
- **dataclasses**：数据类定义
- **enum**：枚举类型

### LLM服务

- **千问（Qianwen）**：阿里云大模型
- **DeepSeek**：DeepSeek Chat / DeepSeek-Reasoner

### 项目结构

```
panda_werewolf/
├── core/              # 核心模块
│   ├── game_engine.py
│   ├── game_state.py
│   ├── message_bus.py
│   ├── game_info_manager.py
│   └── player_memory.py
├── ai/                # AI相关
│   ├── ai_player.py
│   ├── decision_maker.py
│   └── prompts/       # Prompt模块
├── phases/            # 游戏阶段
│   ├── night_phase.py
│   ├── day_phase.py
│   └── voting_phase.py
├── services/          # 服务层
│   ├── llm_service.py
│   ├── model_manager.py
│   └── model_factory.py
└── utils/            # 工具函数
    ├── formatter.py
    └── game_replay.py
```

---

## 扩展性设计

### 1. 角色扩展

通过`Role`类定义新角色，系统自动支持：

```python
class NewRole(Role):
    name = "新角色"
    team = Team.GOOD
    night_action = True
    
    def night_action(self, game_state):
        # 实现夜晚行动
        pass
```

### 2. 模型扩展

通过`BaseLLMService`接口实现新模型：

```python
class NewModelService(BaseLLMService):
    def generate_text(self, messages, **kwargs):
        # 实现模型调用
        pass
```

### 3. 阶段扩展

通过`Phase`基类实现新阶段：

```python
class NewPhase:
    async def execute(self):
        # 实现阶段逻辑
        pass
```

### 4. 订阅规则扩展

通过`SubscriptionRule`接口实现新规则：

```python
class NewRule(SubscriptionRule):
    def matches(self, message: Message, subscriber: Player) -> bool:
        # 实现匹配逻辑
        pass
```

---

## 总结

Panda Werewolf 项目在以下方面具有创新性：

1. **消息总线系统**：采用发布订阅模式，实现信息深度解耦
2. **信息权限管理**：严格的信息可见性控制，确保游戏公平性
3. **玩家记忆系统**：结构化的记忆管理，支持AI推理
4. **层次化Prompt架构**：从元理解到具体策略，逐层深入
5. **多模型支持**：灵活分配不同模型，实现差异化AI能力
6. **完整复盘系统**：双格式输出，完整记录游戏过程

这些设计使得项目不仅实现了完整的游戏功能，还具备了良好的扩展性和可维护性。

---

**文档版本**：v1.0  
**最后更新**：2024-11-10  
**作者**：Panda Werewolf Team

