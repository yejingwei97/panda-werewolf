"""
玩家模型
"""
from typing import Optional, List, Dict, Any
from .role import Role, Team


class Player:
    """玩家类"""
    
    def __init__(self, player_id: int, name: str, role: Role):
        self.player_id = player_id
        self.name = name
        self.role = role
        self.alive = True
        self.speeches: List[str] = []  # 发言历史
        self.votes: List[Dict[str, Any]] = []  # 投票历史
        self.night_actions: List[Dict[str, Any]] = []  # 夜晚行动历史
        self.is_sheriff: bool = False  # 是否是警长
        # 女巫特殊属性
        self.has_antidote: bool = False  # 是否有解药（女巫专用）
        self.has_poison: bool = False  # 是否有毒药（女巫专用）
        self.was_poisoned: bool = False  # 是否被女巫毒死（猎人/狼王专用，被毒死不能开枪）
        self.antidote_used_on_self: bool = False  # 女巫是否已对自己使用过解药（首夜后不可自救）
        # 白痴特殊属性
        self.idiot_revealed: bool = False  # 是否已发动白痴技能（被投票淘汰但未死亡）
        self.idiot_can_speak: bool = True  # 白痴是否保留发言权（翻牌后失去投票权但保留发言权）
        # 猎人特殊属性
        self.hunter_shot_used: bool = False  # 猎人是否已使用开枪技能
        # 狼王特殊属性
        self.wolf_king_shot_used: bool = False  # 狼王是否已使用开枪技能
        self.is_suicide: bool = False  # 是否是自爆（自爆的狼王不能开枪）
    
    def kill(self, death_type: str = "normal"):
        """
        玩家死亡
        
        Args:
            death_type: 死亡类型 ("normal", "poison", "hunter") - poison表示被女巫毒死
        """
        self.alive = False
        if death_type == "poison":
            self.was_poisoned = True
    
    def revive(self):
        """玩家复活（用于某些特殊角色）"""
        self.alive = True
    
    def add_speech(self, speech: str):
        """添加发言"""
        self.speeches.append(speech)
    
    def add_vote(self, target_id: int, round_number: int):
        """添加投票记录"""
        self.votes.append({
            "target_id": target_id,
            "round": round_number
        })
    
    def add_night_action(self, action_type: str, target_id: Optional[int], 
                        result: Optional[Any] = None):
        """添加夜晚行动"""
        self.night_actions.append({
            "action_type": action_type,
            "target_id": target_id,
            "result": result
        })
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "player_id": self.player_id,
            "name": self.name,
            "role": self.role.name,
            "team": self.role.team.value,
            "alive": self.alive
        }
    
    def __repr__(self):
        return f"{self.player_id}号玩家 ({self.name}) - {self.role.name} - {'Alive' if self.alive else 'Dead'}"
    
    def get_display_name(self) -> str:
        """获取显示名称（用于游戏内显示）"""
        return f"{self.player_id}号玩家"
    
    @staticmethod
    def format_player_id(player_id: int) -> str:
        """格式化玩家ID为显示名称"""
        return f"{player_id}号玩家"

