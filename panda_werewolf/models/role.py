"""
角色定义模块
"""
from enum import Enum
from typing import Dict, Any


class Team(Enum):
    """阵营"""
    GOOD = "good"  # 好人阵营
    EVIL = "evil"  # 狼人阵营


class Role:
    """角色类"""
    
    def __init__(self, name: str, team: Team, night_action: bool = False, 
                 description: str = "", win_condition: str = ""):
        self.name = name
        self.team = team
        self.night_action = night_action
        self.description = description
        self.win_condition = win_condition
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "team": self.team.value,
            "night_action": self.night_action,
            "description": self.description,
            "win_condition": self.win_condition
        }


# 预定义角色
ROLES = {
    "werewolf": Role(
        name="狼人",
        team=Team.EVIL,
        night_action=True,
        description="夜晚可以攻击一名玩家，目标是消灭所有好人",
        win_condition="狼人数量 >= 好人数量"
    ),
    "villager": Role(
        name="村民",
        team=Team.GOOD,
        night_action=False,
        description="普通村民，没有特殊能力，需要在白天找出狼人",
        win_condition="所有狼人被淘汰"
    ),
    "seer": Role(
        name="预言家",
        team=Team.GOOD,
        night_action=True,
        description="夜晚可以查验一名玩家的身份，目标是找出狼人",
        win_condition="所有狼人被淘汰"
    ),
    "witch": Role(
        name="女巫",
        team=Team.GOOD,
        night_action=True,
        description="拥有一瓶解药（可救人）和一瓶毒药（可毒人），每晚只能使用一瓶，目标是帮助好人阵营",
        win_condition="所有狼人被淘汰"
    ),
    "hunter": Role(
        name="猎人",
        team=Team.GOOD,
        night_action=False,
        description="死亡时可以开枪带走一名玩家（被女巫毒死不能开枪），目标是帮助好人阵营",
        win_condition="所有狼人被淘汰"
    ),
    "idiot": Role(
        name="白痴",
        team=Team.GOOD,
        night_action=False,
        description="被投票淘汰时不会死亡，但失去投票权（保留发言权），目标是帮助好人阵营",
        win_condition="所有狼人被淘汰"
    ),
    "wolf_king": Role(
        name="狼王",
        team=Team.EVIL,
        night_action=True,
        description="拥有狼人所有能力，被投票放逐或被猎人开枪时可以开枪带走一名玩家（被女巫毒杀不能开枪），目标是消灭所有好人",
        win_condition="狼人数量 >= 好人数量"
    )
}


def get_role(role_name: str) -> Role:
    """获取角色"""
    return ROLES.get(role_name.lower())

