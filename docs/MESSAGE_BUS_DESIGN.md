# 消息总线系统设计文档

## 概述

本文档描述了基于发布订阅模式的消息总线系统，实现了游戏信息的生产、储存、接收的深度解耦。

## 核心设计原则

1. **解耦**：信息发送端和接收端完全解耦，通过消息总线通信
2. **标准化**：所有信息都通过标准化的消息格式传递
3. **订阅规则**：角色只订阅允许订阅的信息，通过订阅规则自动过滤
4. **可扩展**：支持灵活的订阅规则组合，易于扩展新的信息类型和规则

## 架构组件

### 1. 消息格式 (Message)

标准化的消息格式，包含：
- **消息标识**：唯一ID、类型、时间戳
- **游戏上下文**：轮次、阶段
- **消息内容**：实际数据
- **可见性规则**：控制谁可以看到此消息
- **优先级**：消息重要性

```python
@dataclass
class Message:
    message_id: str
    message_type: MessageType
    round_number: int
    phase: str
    content: Dict[str, Any]
    visibility_rules: Dict[str, Any]  # 可见性控制
    source: str
    priority: MessagePriority
```

### 2. 消息总线 (MessageBus)

中心化的消息分发系统：
- **发布消息**：接收发布者发布的消息
- **订阅管理**：管理订阅者和订阅规则
- **自动分发**：根据订阅规则自动分发给匹配的订阅者
- **消息存储**：存储所有消息（用于查询和复盘）

### 3. 订阅规则 (SubscriptionRule)

定义消息过滤规则，支持多种规则类型：

#### 基础规则
- **PublicMessageRule**：公共消息（所有人可见）
- **TeamMessageRule**：阵营消息（特定阵营可见）
- **RoleMessageRule**：角色消息（特定角色可见）
- **PrivateMessageRule**：私有消息（特定玩家可见）

#### 高级规则
- **BeforePositionRule**：前置位信息（只能看到自己位置之前的发言）
- **MessageTypeRule**：消息类型过滤
- **RoundRangeRule**：轮次范围过滤
- **PhaseRule**：阶段过滤
- **ExcludePlayerRule**：排除玩家规则

#### 组合规则
- **CompositeRule**：支持 AND/OR 逻辑组合

### 4. 订阅者 (Subscriber)

玩家订阅消息的封装：
- **订阅规则**：定义接收哪些消息
- **消息接收**：自动接收匹配的消息
- **回调函数**：消息到达时的回调（可选）

## 信息可见性类型

1. **public**：公开信息，所有人可见
2. **team**：阵营信息，特定阵营可见（good/evil）
3. **role**：角色专属信息，特定角色可见
4. **private**：私有信息，特定玩家可见
5. **god_only**：上帝视角信息，仅用于复盘

## 消息类型

### 公开信息
- `GAME_START`：游戏开始
- `ROUND_START`：轮次开始
- `DEATH_ANNOUNCEMENT`：死亡公告
- `SPEECH`：玩家发言
- `VOTE`：投票记录
- `VOTE_RESULT`：投票结果
- `SHERIFF_ELECTION`：警长竞选

### 阵营信息
- `WEREWOLF_DISCUSSION`：狼人讨论
- `WEREWOLF_VOTE`：狼人投票

### 角色专属信息
- `SEER_RESULT`：预言家验人结果
- `WITCH_DEATH_INFO`：女巫看到的刀口信息
- `HUNTER_CHOICE`：猎人开枪选择

### 私有信息
- `ROLE_ASSIGNMENT`：角色分配
- `SKILL_RESULT`：技能使用结果

## 使用流程

### 1. 初始化

```python
# 创建消息总线
message_bus = MessageBus()

# 为每个玩家创建订阅
for player in players:
    rules = create_default_subscription(player, all_players)
    subscriber = Subscriber(player, rules, rule_operator="OR")
    message_bus.subscribe(subscriber)
```

### 2. 发布消息

```python
# 通过消息总线发布消息
msg = create_message(
    message_type=MessageType.SPEECH,
    round_number=1,
    phase="day",
    content={"player_id": 1, "speech": "..."},
    visibility="public",
    speech_order=1  # 发言顺序（用于前置位规则）
)
message_bus.publish(msg)
```

### 3. 接收消息

```python
# 玩家从消息总线获取消息
messages = message_bus.get_messages_for_player(player)
# 消息已根据订阅规则自动过滤
```

### 4. 动态更新订阅规则

```python
# 在发言时动态添加前置位规则
if player.player_id in player_subscribers:
    subscriber = player_subscribers[player.player_id]
    before_position_rule = BeforePositionRule(speech_order, all_players)
    subscriber.rules.append(before_position_rule)
```

## 前置位信息处理

前置位信息是发言阶段的重要特性：玩家只能看到自己发言位置之前的发言。

### 实现方式

1. **消息包含发言顺序**：发布发言消息时包含 `speech_order` 字段
2. **订阅规则过滤**：`BeforePositionRule` 检查消息的 `speech_order`，只允许接收小于自己位置的发言
3. **动态更新**：在发言时动态添加前置位规则到订阅者

### 示例

```python
# 玩家在第3位发言
subscriber = player_subscribers[player_id]
before_position_rule = BeforePositionRule(3, all_players)
subscriber.rules.append(before_position_rule)

# 发布第2位玩家的发言（speech_order=2）
msg = create_message(
    message_type=MessageType.SPEECH,
    speech_order=2,
    ...
)
message_bus.publish(msg)
# 第3位玩家可以接收（2 < 3）

# 发布第4位玩家的发言（speech_order=4）
msg = create_message(
    message_type=MessageType.SPEECH,
    speech_order=4,
    ...
)
message_bus.publish(msg)
# 第3位玩家不能接收（4 >= 3）
```

## 向后兼容

为了保持向后兼容，系统同时维护两套系统：
1. **消息总线**：新的发布订阅系统（主要使用）
2. **信息管理器**：原有的信息管理系统（保留用于复盘和兼容）

消息发布时会同时：
- 发布到消息总线（供玩家订阅）
- 添加到信息管理器（用于复盘和兼容）

## 优势

1. **解耦**：发送端和接收端完全解耦，易于维护和扩展
2. **标准化**：统一的消息格式，确保信息传递的一致性
3. **灵活性**：灵活的订阅规则，支持复杂的过滤需求
4. **可扩展**：易于添加新的消息类型和订阅规则
5. **正确性**：通过订阅规则自动过滤，确保信息交流的正确性

## 文件结构

- `panda_werewolf/core/message_bus.py`：消息总线核心实现
- `panda_werewolf/core/god_role.py`：消息发布（已更新）
- `panda_werewolf/core/player_memory.py`：消息接收（已更新）
- `panda_werewolf/core/game_engine.py`：消息总线初始化（已更新）
- `panda_werewolf/phases/day_phase.py`：前置位规则应用（已更新）

## 未来扩展

1. **消息持久化**：支持消息的持久化存储
2. **消息重放**：支持消息的重新分发
3. **性能优化**：优化大量消息时的分发性能
4. **监控和统计**：添加消息分发的监控和统计功能

