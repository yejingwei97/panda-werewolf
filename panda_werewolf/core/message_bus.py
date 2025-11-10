"""
游戏消息总线系统
基于发布订阅模式，实现信息生产、存储、接收的深度解耦

工作模式：纯拉取模式
- 发布消息时：只存储到消息历史，不立即分发
- 拉取消息时：从消息历史中实时过滤，根据订阅规则匹配
- 优势：内存占用更少，订阅规则更灵活，实现更简单
"""
from typing import List, Dict, Any, Optional, Callable, Set
from enum import Enum
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
import uuid
import time
from panda_common.logger_config import logger
from panda_werewolf.models.player import Player
from panda_werewolf.models.role import Team


class MessageType(Enum):
    """消息类型枚举"""
    # 公开信息
    DEATH_ANNOUNCEMENT = "death_announcement"      # 死亡公告
    DEATH_INFO = "death_info"                      # 死亡信息（投票淘汰等详细信息）
    LAST_WORDS = "last_words"                      # 遗言
    SPEECH = "speech"                              # 玩家发言
    VOTE = "vote"                                  # 投票记录
    VOTE_RESULT = "vote_result"                    # 投票结果
    SHERIFF_ELECTION = "sheriff_election"          # 警长竞选
    GAME_START = "game_start"                      # 游戏开始
    ROUND_START = "round_start"                    # 轮次开始
    
    # 阵营信息
    WEREWOLF_DISCUSSION = "werewolf_discussion"    # 狼人讨论
    WEREWOLF_VOTE = "werewolf_vote"                # 狼人投票
    
    # 角色专属信息
    SEER_RESULT = "seer_result"                    # 预言家验人结果
    WITCH_DEATH_INFO = "witch_death_info"          # 女巫看到的刀口信息
    HUNTER_CHOICE = "hunter_choice"                # 猎人开枪选择
    
    # 私有信息
    ROLE_ASSIGNMENT = "role_assignment"            # 角色分配
    SKILL_RESULT = "skill_result"                 # 技能使用结果
    
    # 系统信息
    NIGHT_COMPLETE = "night_complete"              # 夜晚完成
    DAY_START = "day_start"                        # 白天开始
    GAME_END = "game_end"                          # 游戏结束


class MessagePriority(Enum):
    """消息优先级"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class Message:
    """
    标准消息格式
    
    所有游戏信息都通过此格式传递
    """
    # 消息标识
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    message_type: MessageType = MessageType.SPEECH
    
    # 游戏上下文
    round_number: int = 0
    phase: str = ""  # night/day/voting/sheriff
    timestamp: float = field(default_factory=time.time)
    
    # 消息内容
    content: Dict[str, Any] = field(default_factory=dict)
    
    # 消息元数据
    source: str = "system"  # god/player/system
    source_player_id: Optional[int] = None  # 如果来源是玩家
    
    # 可见性控制（用于订阅过滤）
    visibility_rules: Dict[str, Any] = field(default_factory=dict)
    """
    可见性规则字典，支持以下键：
    - visibility: str 可见性类型 ("public", "team", "role", "private", "god_only")
    - allowed_roles: List[str] 允许的角色列表（role可见性时使用）
    - target_player_ids: List[int] 目标玩家ID列表（private可见性时使用）
    - team: str 阵营 ("good" 或 "evil"，team可见性时使用）
    - exclude_player_ids: List[int] 排除的玩家ID列表
    - speech_order: int 发言顺序（用于前置位规则）
    """
    
    # 优先级
    priority: MessagePriority = MessagePriority.NORMAL
    
    # 其他元数据
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "message_id": self.message_id,
            "message_type": self.message_type.value,
            "round_number": self.round_number,
            "phase": self.phase,
            "timestamp": self.timestamp,
            "content": self.content,
            "source": self.source,
            "source_player_id": self.source_player_id,
            "visibility_rules": self.visibility_rules,
            "priority": self.priority.value,
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Message':
        """从字典创建消息"""
        msg = cls(
            message_id=data.get("message_id", str(uuid.uuid4())),
            message_type=MessageType(data["message_type"]),
            round_number=data["round_number"],
            phase=data.get("phase", ""),
            timestamp=data.get("timestamp", time.time()),
            content=data.get("content", {}),
            source=data.get("source", "system"),
            source_player_id=data.get("source_player_id"),
            visibility_rules=data.get("visibility_rules", {}),
            priority=MessagePriority(data.get("priority", 2)),
            metadata=data.get("metadata", {})
        )
        return msg


class SubscriptionRule(ABC):
    """订阅规则抽象基类"""
    
    @abstractmethod
    def matches(self, message: Message, subscriber: Player) -> bool:
        """
        检查消息是否匹配订阅规则
        
        Args:
            message: 消息对象
            subscriber: 订阅者（玩家）
        
        Returns:
            是否匹配
        """
        pass
    
    def __str__(self) -> str:
        return self.__class__.__name__


class PublicMessageRule(SubscriptionRule):
    """公共消息规则 - 所有玩家可见"""
    
    def matches(self, message: Message, subscriber: Player) -> bool:
        visibility = message.visibility_rules.get("visibility")
        # 支持多种表示方式
        return visibility in ["public", "PUBLIC"] or visibility is None


class TeamMessageRule(SubscriptionRule):
    """阵营消息规则 - 特定阵营可见"""
    
    def __init__(self, team: Team):
        self.team = team
    
    def matches(self, message: Message, subscriber: Player) -> bool:
        msg_team = message.visibility_rules.get("team")
        if msg_team is None:
            return False
        return (subscriber.role.team == self.team and 
                subscriber.role.team.value == msg_team)


class RoleMessageRule(SubscriptionRule):
    """角色消息规则 - 特定角色可见"""
    
    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = set(allowed_roles)
    
    def matches(self, message: Message, subscriber: Player) -> bool:
        msg_roles = message.visibility_rules.get("allowed_roles", [])
        return subscriber.role.name in msg_roles


class PrivateMessageRule(SubscriptionRule):
    """私有消息规则 - 特定玩家可见"""
    
    def matches(self, message: Message, subscriber: Player) -> bool:
        target_ids = message.visibility_rules.get("target_player_ids", [])
        return subscriber.player_id in target_ids


class MessageTypeRule(SubscriptionRule):
    """消息类型规则 - 特定类型消息"""
    
    def __init__(self, message_types: List[MessageType]):
        self.message_types = set(message_types)
    
    def matches(self, message: Message, subscriber: Player) -> bool:
        return message.message_type in self.message_types


class RoundRangeRule(SubscriptionRule):
    """轮次范围规则 - 特定轮次范围"""
    
    def __init__(self, start_round: Optional[int] = None, end_round: Optional[int] = None):
        self.start_round = start_round
        self.end_round = end_round
    
    def matches(self, message: Message, subscriber: Player) -> bool:
        if self.start_round is not None and message.round_number < self.start_round:
            return False
        if self.end_round is not None and message.round_number > self.end_round:
            return False
        return True


class PhaseRule(SubscriptionRule):
    """阶段规则 - 特定阶段"""
    
    def __init__(self, phases: List[str]):
        self.phases = set(phases)
    
    def matches(self, message: Message, subscriber: Player) -> bool:
        return message.phase in self.phases


class BeforePositionRule(SubscriptionRule):
    """前置位信息规则 - 只能看到自己发言位置之前的发言"""
    
    def __init__(self, player_position: int, all_players: List[Player]):
        """
        Args:
            player_position: 玩家在当前轮次的发言位置（1-based）
            all_players: 所有玩家列表（用于获取发言顺序）
        """
        self.player_position = player_position
        self.all_players = all_players
    
    def matches(self, message: Message, subscriber: Player) -> bool:
        # 只对发言消息应用前置位规则
        if message.message_type != MessageType.SPEECH:
            return True  # 非发言消息不受此规则限制
        
        # 检查消息中是否包含发言顺序信息
        speech_order = message.content.get("speech_order")
        if speech_order is None:
            return True  # 没有顺序信息，允许接收
        
        # 只能看到自己位置之前的发言
        return speech_order < self.player_position


class ExcludePlayerRule(SubscriptionRule):
    """排除玩家规则 - 排除特定玩家"""
    
    def __init__(self, excluded_player_ids: List[int]):
        self.excluded_player_ids = set(excluded_player_ids)
    
    def matches(self, message: Message, subscriber: Player) -> bool:
        # 如果消息来源是被排除的玩家，则不接收
        if message.source_player_id in self.excluded_player_ids:
            return False
        
        # 检查消息的排除列表
        exclude_list = message.visibility_rules.get("exclude_player_ids", [])
        return subscriber.player_id not in exclude_list


class CompositeRule(SubscriptionRule):
    """组合规则 - 多个规则的逻辑组合"""
    
    def __init__(self, rules: List[SubscriptionRule], operator: str = "AND"):
        """
        Args:
            rules: 规则列表
            operator: 逻辑运算符 ("AND" 或 "OR")
        """
        self.rules = rules
        self.operator = operator.upper()
    
    def matches(self, message: Message, subscriber: Player) -> bool:
        if not self.rules:
            return True
        
        if self.operator == "AND":
            return all(rule.matches(message, subscriber) for rule in self.rules)
        else:  # OR
            return any(rule.matches(message, subscriber) for rule in self.rules)


class Subscriber:
    """订阅者 - 玩家订阅消息的封装（纯拉取模式）"""
    
    def __init__(self, player: Player, rules: List[SubscriptionRule], callback: Optional[Callable] = None, 
                 rule_operator: str = "OR"):
        """
        初始化订阅者
        
        Args:
            player: 玩家对象
            rules: 订阅规则列表
            callback: 消息到达时的回调函数（可选，纯拉取模式下不自动调用）
            rule_operator: 规则组合运算符 ("AND" 或 "OR"，默认 "OR")
        """
        self.player = player
        self.rules = rules
        self.callback = callback  # 保留接口，但纯拉取模式下不自动调用
        self.rule_operator = rule_operator.upper()
        self.subscription_id = str(uuid.uuid4())
    
    def should_receive(self, message: Message) -> bool:
        """
        检查是否应该接收此消息（用于实时过滤）
        
        Args:
            message: 消息对象
        
        Returns:
            是否匹配订阅规则
        """
        if not self.rules:
            return True
        
        if self.rule_operator == "AND":
            # 所有规则都必须匹配
            return all(rule.matches(message, self.player) for rule in self.rules)
        else:  # OR
            # 任一规则匹配即可
            return any(rule.matches(message, self.player) for rule in self.rules)


class MessageBus:
    """
    消息总线 - 游戏信息的中心分发系统（纯拉取模式）
    
    职责：
    1. 接收发布者发布的消息并存储
    2. 根据订阅规则在拉取时实时过滤消息
    3. 存储所有消息（用于查询和复盘）
    
    工作模式：
    - 发布消息时：只存储到消息历史，不立即分发
    - 拉取消息时：从消息历史中实时过滤，根据订阅规则匹配
    - 优势：内存占用更少，订阅规则更灵活，实现更简单
    """
    
    def __init__(self):
        """初始化消息总线"""
        # 订阅者管理
        self.subscribers: Dict[str, Subscriber] = {}  # {subscription_id: Subscriber}
        self.player_subscriptions: Dict[int, List[str]] = {}  # {player_id: [subscription_id, ...]}
        
        # 消息存储
        self.message_history: List[Message] = []
        self.message_index: Dict[str, Message] = {}  # {message_id: Message}
        self.round_messages: Dict[int, List[str]] = {}  # {round_number: [message_id, ...]}
        
        # 统计信息
        self.stats = {
            "total_messages": 0,
            "messages_by_type": {},
            "messages_by_round": {},
            "subscription_count": 0
        }
    
    def subscribe(self, subscriber: Subscriber) -> str:
        """
        注册订阅者
        
        Args:
            subscriber: 订阅者对象
        
        Returns:
            订阅ID
        """
        subscription_id = subscriber.subscription_id
        self.subscribers[subscription_id] = subscriber
        
        # 更新玩家订阅索引
        player_id = subscriber.player.player_id
        if player_id not in self.player_subscriptions:
            self.player_subscriptions[player_id] = []
        self.player_subscriptions[player_id].append(subscription_id)
        
        self.stats["subscription_count"] = len(self.subscribers)
        logger.debug(f"玩家 {player_id} 注册订阅: {subscription_id}")
        
        return subscription_id
    
    def unsubscribe(self, subscription_id: str):
        """取消订阅"""
        if subscription_id not in self.subscribers:
            return
        
        subscriber = self.subscribers[subscription_id]
        player_id = subscriber.player.player_id
        
        # 从订阅者列表移除
        del self.subscribers[subscription_id]
        
        # 从玩家订阅索引移除
        if player_id in self.player_subscriptions:
            self.player_subscriptions[player_id].remove(subscription_id)
            if not self.player_subscriptions[player_id]:
                del self.player_subscriptions[player_id]
        
        self.stats["subscription_count"] = len(self.subscribers)
        logger.debug(f"玩家 {player_id} 取消订阅: {subscription_id}")
    
    def publish(self, message: Message) -> List[str]:
        """
        发布消息到总线（纯拉取模式：只存储，不立即分发）
        
        Args:
            message: 消息对象
        
        Returns:
            匹配此消息的订阅者ID列表（仅用于统计，不实际分发）
        """
        # 存储消息
        self.message_history.append(message)
        self.message_index[message.message_id] = message
        
        # 更新轮次索引
        if message.round_number not in self.round_messages:
            self.round_messages[message.round_number] = []
        self.round_messages[message.round_number].append(message.message_id)
        
        # 更新统计
        self.stats["total_messages"] += 1
        msg_type = message.message_type.value
        self.stats["messages_by_type"][msg_type] = self.stats["messages_by_type"].get(msg_type, 0) + 1
        
        # 计算匹配的订阅者（仅用于统计，不实际分发）
        matched_subscription_ids = []
        for subscription_id, subscriber in self.subscribers.items():
            if subscriber.should_receive(message):
                matched_subscription_ids.append(subscription_id)
        
        logger.debug(
            f"发布消息: {message.message_type.value} "
            f"(轮次{message.round_number}, 阶段{message.phase}) "
            f"-> {len(matched_subscription_ids)} 个订阅者匹配（纯拉取模式）"
        )
        
        return matched_subscription_ids
    
    def get_messages_for_player(self, 
                                player: Player,
                                message_type: Optional[MessageType] = None,
                                round_number: Optional[int] = None,
                                phase: Optional[str] = None) -> List[Message]:
        """
        获取玩家应该接收的消息（纯拉取模式：实时从消息历史过滤）
        
        Args:
            player: 玩家对象
            message_type: 消息类型过滤
            round_number: 轮次过滤
            phase: 阶段过滤
        
        Returns:
            消息列表
        """
        # 找到玩家的所有订阅
        subscription_ids = self.player_subscriptions.get(player.player_id, [])
        
        if not subscription_ids:
            return []
        
        # 从消息历史中实时过滤
        all_messages = []
        message_ids_seen = set()
        
        for message in self.message_history:
            # 应用基础过滤
            if message_type and message.message_type != message_type:
                continue
            if round_number is not None and message.round_number != round_number:
                continue
            if phase and message.phase != phase:
                continue
            
            # 检查是否匹配玩家的任一订阅规则
            matched = False
            for subscription_id in subscription_ids:
                subscriber = self.subscribers.get(subscription_id)
                if subscriber and subscriber.should_receive(message):
                    matched = True
                    break
            
            if matched and message.message_id not in message_ids_seen:
                all_messages.append(message)
                message_ids_seen.add(message.message_id)
        
        # 按时间戳排序
        all_messages.sort(key=lambda x: x.timestamp)
        
        return all_messages
    
    def get_all_messages(self,
                        message_type: Optional[MessageType] = None,
                        round_number: Optional[int] = None,
                        phase: Optional[str] = None) -> List[Message]:
        """
        获取所有消息（用于复盘和调试）
        
        Args:
            message_type: 消息类型过滤
            round_number: 轮次过滤
            phase: 阶段过滤
        
        Returns:
            消息列表
        """
        messages = self.message_history
        
        if message_type:
            messages = [m for m in messages if m.message_type == message_type]
        
        if round_number is not None:
            messages = [m for m in messages if m.round_number == round_number]
        
        if phase:
            messages = [m for m in messages if m.phase == phase]
        
        messages.sort(key=lambda x: x.timestamp)
        return messages
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            **self.stats,
            "messages_by_round": {
                round_num: len(msg_ids)
                for round_num, msg_ids in self.round_messages.items()
            },
            "total_subscribers": len(self.subscribers),
            "players_with_subscriptions": len(self.player_subscriptions)
        }
    
    def clear(self):
        """清空所有消息和订阅（游戏重置时使用）"""
        self.subscribers.clear()
        self.player_subscriptions.clear()
        self.message_history.clear()
        self.message_index.clear()
        self.round_messages.clear()
        self.stats = {
            "total_messages": 0,
            "messages_by_type": {},
            "messages_by_round": {},
            "subscription_count": 0
        }
        logger.info("消息总线已清空")

    def export_for_replay(self) -> Dict[str, Any]:
        """
        导出消息历史用于复盘
        
        Returns:
            包含所有消息的字典
        """
        return {
            "messages": [msg.to_dict() for msg in self.message_history],
            "statistics": self.get_statistics(),
            "total_messages": len(self.message_history)
        }


# 便捷函数：创建标准订阅规则
def create_default_subscription(player: Player, 
                                all_players: List[Player] = None,
                                speech_position: Optional[int] = None) -> List[SubscriptionRule]:
    """
    为玩家创建默认订阅规则
    
    默认订阅：
    - 所有公共消息
    - 自己阵营的消息
    - 自己角色的专属消息
    - 发给自己的私有消息
    - 前置位发言（如果提供speech_position）
    
    Args:
        player: 玩家对象
        all_players: 所有玩家列表（用于前置位规则）
        speech_position: 玩家在当前轮次的发言位置（1-based，用于前置位规则）
    
    Returns:
        订阅规则列表（用OR组合）
    """
    rules = []
    
    # 公共消息
    rules.append(PublicMessageRule())
    
    # 阵营消息
    if player.role.team == Team.EVIL:
        rules.append(TeamMessageRule(Team.EVIL))
    elif player.role.team == Team.GOOD:
        rules.append(TeamMessageRule(Team.GOOD))
    
    # 角色专属消息（根据角色动态添加）
    role_specific_rules = {
        "预言家": [MessageType.SEER_RESULT],
        "女巫": [MessageType.WITCH_DEATH_INFO],
        "猎人": [MessageType.HUNTER_CHOICE],
    }
    
    if player.role.name in role_specific_rules:
        rules.append(MessageTypeRule(role_specific_rules[player.role.name]))
    
    # 私有消息
    rules.append(PrivateMessageRule())
    
    # 前置位发言规则（如果提供了发言位置）
    if speech_position is not None and all_players:
        rules.append(BeforePositionRule(speech_position, all_players))
    
    # 返回规则列表，默认使用 OR 组合（满足任一即可）
    return rules


# 便捷函数：创建标准消息
def create_message(
    message_type: MessageType,
    round_number: int,
    phase: str,
    content: Dict[str, Any],
    visibility: str = "public",
    allowed_roles: Optional[List[str]] = None,
    target_player_ids: Optional[List[int]] = None,
    team: Optional[str] = None,
    exclude_player_ids: Optional[List[int]] = None,
    source: str = "system",
    source_player_id: Optional[int] = None,
    priority: MessagePriority = MessagePriority.NORMAL,
    speech_order: Optional[int] = None,
    **metadata
) -> Message:
    """
    创建标准消息的便捷函数
    
    Args:
        message_type: 消息类型
        round_number: 轮次
        phase: 阶段
        content: 消息内容
        visibility: 可见性 ("public", "team", "role", "private", "god_only")
        allowed_roles: 允许的角色列表（role可见性时使用）
        target_player_ids: 目标玩家ID列表（private可见性时使用）
        team: 阵营 ("good" 或 "evil"，team可见性时使用）
        exclude_player_ids: 排除的玩家ID列表
        source: 来源
        source_player_id: 来源玩家ID
        priority: 优先级
        speech_order: 发言顺序（用于前置位规则）
        **metadata: 其他元数据
    
    Returns:
        Message对象
    """
    visibility_rules = {"visibility": visibility}
    
    if allowed_roles:
        visibility_rules["allowed_roles"] = allowed_roles
    
    if target_player_ids:
        visibility_rules["target_player_ids"] = target_player_ids
    
    if team:
        visibility_rules["team"] = team
    
    if exclude_player_ids:
        visibility_rules["exclude_player_ids"] = exclude_player_ids
    
    if speech_order is not None:
        visibility_rules["speech_order"] = speech_order
        # 同时将发言顺序添加到content中，方便订阅规则使用
        content["speech_order"] = speech_order
    
    return Message(
        message_type=message_type,
        round_number=round_number,
        phase=phase,
        content=content,
        visibility_rules=visibility_rules,
        source=source,
        source_player_id=source_player_id,
        priority=priority,
        metadata=metadata
    )

