"""
信息权限管理
定义信息可见性规则和权限验证
"""
from enum import Enum
from typing import List, Dict, Any
from panda_werewolf.models.player import Player
from panda_werewolf.models.role import Team


class InfoVisibility(Enum):
    """信息可见性级别"""
    PUBLIC = "public"                    # 所有人可见
    TEAM_WEREWOLF = "team_werewolf"     # 狼人阵营可见
    TEAM_GOOD = "team_good"             # 好人阵营可见（特定情况）
    ROLE_SPECIFIC = "role_specific"     # 特定角色可见
    PRIVATE = "private"                 # 仅个人可见
    GOD_ONLY = "god_only"               # 仅上帝视角（复盘用）


class GameInfo:
    """标准化的游戏信息对象"""
    
    def __init__(self, 
                 info_type: str,
                 round_number: int,
                 phase: str,
                 visibility: InfoVisibility,
                 content: Dict[str, Any],
                 source: str = "god",
                 target_ids: List[int] = None,
                 allowed_roles: List[str] = None,
                 metadata: Dict[str, Any] = None):
        """
        初始化游戏信息对象
        
        Args:
            info_type: 信息类型（如 "death_announcement", "seer_result"）
            round_number: 轮次
            phase: 阶段（night/day/voting）
            visibility: 可见性级别
            content: 实际内容
            source: 信息来源（god/player/system）
            target_ids: 目标玩家ID列表（用于PRIVATE）
            allowed_roles: 允许的角色列表（用于ROLE_SPECIFIC）
            metadata: 元数据
        """
        import uuid
        import time
        
        self.info_id = str(uuid.uuid4())
        self.info_type = info_type
        self.round_number = round_number
        self.phase = phase
        self.visibility = visibility
        self.content = content
        self.source = source
        self.target_ids = target_ids or []
        self.allowed_roles = allowed_roles or []
        self.metadata = metadata or {}
        self.timestamp = time.time()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "info_id": self.info_id,
            "info_type": self.info_type,
            "round_number": self.round_number,
            "phase": self.phase,
            "visibility": self.visibility.value,
            "content": self.content,
            "source": self.source,
            "target_ids": self.target_ids,
            "allowed_roles": self.allowed_roles,
            "metadata": self.metadata,
            "timestamp": self.timestamp
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'GameInfo':
        """从字典创建对象"""
        info = cls(
            info_type=data["info_type"],
            round_number=data["round_number"],
            phase=data["phase"],
            visibility=InfoVisibility(data["visibility"]),
            content=data["content"],
            source=data.get("source", "god"),
            target_ids=data.get("target_ids", []),
            allowed_roles=data.get("allowed_roles", []),
            metadata=data.get("metadata", {})
        )
        info.info_id = data["info_id"]
        info.timestamp = data.get("timestamp", info.timestamp)
        return info


class InfoPermission:
    """信息权限验证器"""
    
    @staticmethod
    def can_access(player: Player, info: GameInfo) -> bool:
        """
        检查玩家是否有权限访问某信息
        
        Args:
            player: 玩家对象
            info: 信息对象
        
        Returns:
            是否有权限
        """
        visibility = info.visibility
        
        # 公开信息所有人可见
        if visibility == InfoVisibility.PUBLIC:
            return True
        
        # 狼人阵营信息
        if visibility == InfoVisibility.TEAM_WEREWOLF:
            return player.role.team == Team.EVIL
        
        # 好人阵营信息（较少使用）
        if visibility == InfoVisibility.TEAM_GOOD:
            return player.role.team == Team.GOOD
        
        # 角色专属信息
        if visibility == InfoVisibility.ROLE_SPECIFIC:
            return player.role.name in info.allowed_roles
        
        # 私有信息
        if visibility == InfoVisibility.PRIVATE:
            return player.player_id in info.target_ids
        
        # 上帝视角信息（玩家不可见）
        if visibility == InfoVisibility.GOD_ONLY:
            return False
        
        return False
    
    @staticmethod
    def filter_info_list(player: Player, info_list: List[GameInfo]) -> List[GameInfo]:
        """
        过滤信息列表，只返回玩家有权限访问的信息
        
        Args:
            player: 玩家对象
            info_list: 信息列表
        
        Returns:
            过滤后的信息列表
        """
        return [
            info for info in info_list 
            if InfoPermission.can_access(player, info)
        ]
    
    @staticmethod
    def get_visible_players(info: GameInfo, all_players: List[Player]) -> List[Player]:
        """
        获取能看到某信息的所有玩家
        
        Args:
            info: 信息对象
            all_players: 所有玩家列表
        
        Returns:
            能看到该信息的玩家列表
        """
        return [
            player for player in all_players
            if InfoPermission.can_access(player, info)
        ]


# 常见信息类型的模板定义
INFO_TYPE_TEMPLATES = {
    # 公开信息
    "death_announcement": {
        "visibility": InfoVisibility.PUBLIC,
        "description": "死亡公告",
    },
    "speech": {
        "visibility": InfoVisibility.PUBLIC,
        "description": "玩家发言",
    },
    "vote": {
        "visibility": InfoVisibility.PUBLIC,
        "description": "投票记录",
    },
    "vote_result": {
        "visibility": InfoVisibility.PUBLIC,
        "description": "投票结果",
    },
    "sheriff_election": {
        "visibility": InfoVisibility.PUBLIC,
        "description": "警长竞选",
    },
    "game_start": {
        "visibility": InfoVisibility.PUBLIC,
        "description": "游戏开始",
    },
    "round_start": {
        "visibility": InfoVisibility.PUBLIC,
        "description": "轮次开始",
    },
    
    # 阵营信息
    "werewolf_discussion": {
        "visibility": InfoVisibility.TEAM_WEREWOLF,
        "description": "狼人讨论",
    },
    "werewolf_vote": {
        "visibility": InfoVisibility.TEAM_WEREWOLF,
        "description": "狼人投票",
    },
    
    # 角色专属信息
    "seer_result": {
        "visibility": InfoVisibility.ROLE_SPECIFIC,
        "allowed_roles": ["预言家"],
        "description": "预言家验人结果",
    },
    "witch_death_info": {
        "visibility": InfoVisibility.ROLE_SPECIFIC,
        "allowed_roles": ["女巫"],
        "description": "女巫看到的刀口信息",
    },
    
    # 私有信息
    "role_assignment": {
        "visibility": InfoVisibility.PRIVATE,
        "description": "角色分配",
    },
    "skill_result": {
        "visibility": InfoVisibility.PRIVATE,
        "description": "技能使用结果",
    },
    
    # 上帝视角
    "night_complete_record": {
        "visibility": InfoVisibility.GOD_ONLY,
        "description": "夜晚完整记录",
    },
    "god_view_state": {
        "visibility": InfoVisibility.GOD_ONLY,
        "description": "上帝视角状态",
    }
}


def create_info(info_type: str,
                round_number: int,
                phase: str,
                content: Dict[str, Any],
                **kwargs) -> GameInfo:
    """
    创建标准化的信息对象
    
    Args:
        info_type: 信息类型
        round_number: 轮次
        phase: 阶段
        content: 内容
        **kwargs: 其他参数（会覆盖模板）
    
    Returns:
        GameInfo对象
    """
    # 获取模板
    template = INFO_TYPE_TEMPLATES.get(info_type, {})
    
    # 合并参数
    params = {
        "info_type": info_type,
        "round_number": round_number,
        "phase": phase,
        "content": content,
        "visibility": template.get("visibility", InfoVisibility.PUBLIC),
        "allowed_roles": template.get("allowed_roles", []),
    }
    params.update(kwargs)
    
    return GameInfo(**params)

