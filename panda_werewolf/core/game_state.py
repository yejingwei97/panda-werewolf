"""
游戏状态管理
"""
from typing import List, Dict, Optional, Any
from panda_werewolf.models.player import Player
from panda_werewolf.models.role import Team


class GameEvent:
    """游戏事件"""
    
    def __init__(self, event_type: str, round_number: int, phase: str, 
                 player_id: Optional[int] = None, content: Any = None):
        self.event_type = event_type  # speech, vote, night_action, death, etc.
        self.round_number = round_number
        self.phase = phase  # night, day, voting
        self.player_id = player_id
        self.content = content
        self.timestamp = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "event_type": self.event_type,
            "round_number": self.round_number,
            "phase": self.phase,
            "player_id": self.player_id,
            "content": self.content
        }


class GameState:
    """游戏状态"""
    
    def __init__(self, players: List[Player]):
        self.players = players
        self.round_number = 0
        self.phase = "initialized"  # initialized, night, day, voting, ended
        self.game_history: List[GameEvent] = []
        self.night_actions: Dict[str, Any] = {}  # 当前夜晚的行动
        self.current_voting: Dict[int, int] = {}  # 当前投票 {player_id: target_id}
        self.game_result: Optional[str] = None
        self.sheriff_id: Optional[int] = None  # 警长ID
        self.sheriff_election_done: bool = False  # 是否已完成警长竞选
    
    @property
    def alive_players(self) -> List[Player]:
        """存活玩家"""
        return [p for p in self.players if p.alive]
    
    @property
    def dead_players(self) -> List[Player]:
        """死亡玩家"""
        return [p for p in self.players if not p.alive]
    
    @property
    def werewolves(self) -> List[Player]:
        """狼人玩家"""
        return [p for p in self.alive_players if p.role.team == Team.EVIL]
    
    @property
    def good_players(self) -> List[Player]:
        """好人玩家"""
        return [p for p in self.alive_players if p.role.team == Team.GOOD]
    
    def add_event(self, event: GameEvent):
        """添加游戏事件"""
        self.game_history.append(event)
    
    def record_night_action(self, player_id: int, action_type: str, target_id: Optional[int] = None):
        """记录夜晚行动"""
        if "actions" not in self.night_actions:
            self.night_actions["actions"] = []
        self.night_actions["actions"].append({
            "player_id": player_id,
            "action_type": action_type,
            "target_id": target_id
        })
    
    def get_night_results(self) -> Dict[str, Any]:
        """获取夜晚行动结果"""
        return self.night_actions.copy()
    
    def clear_night_actions(self):
        """清除夜晚行动记录"""
        self.night_actions = {}
    
    def add_vote(self, voter_id: int, target_id: int):
        """添加投票"""
        self.current_voting[voter_id] = target_id
    
    def get_voting_results(self) -> Dict[int, int]:
        """获取投票结果 {target_id: vote_count}"""
        results = {}
        for target_id in self.current_voting.values():
            results[target_id] = results.get(target_id, 0) + 1
        return results
    
    def clear_voting(self):
        """清除投票记录"""
        self.current_voting = {}
    
    def next_round(self):
        """进入下一轮"""
        self.round_number += 1
        self.clear_night_actions()
        self.clear_voting()
    
    def check_game_end(self) -> Optional[str]:
        """
        检查游戏是否结束
        
        规则：
        - 好人胜：所有狼人（包括狼王）出局
        - 狼人胜：所有神职出局 OR 所有平民出局 OR 屠边（狼人数量>=好人数量）
        
        返回: None表示继续，否则返回游戏结果描述
        """
        alive_werewolves = len(self.werewolves)
        alive_good = len(self.good_players)
        
        # 统计存活神职和平民
        alive_gods = [p for p in self.alive_players 
                     if p.role.name in ["预言家", "女巫", "猎人", "白痴"]]
        alive_villagers = [p for p in self.alive_players 
                          if p.role.name == "村民"]
        
        # 好人胜利：所有狼人出局
        if alive_werewolves == 0:
            return "好人阵营胜利！所有狼人（包括狼王）已被淘汰。"
        
        # 狼人胜利条件1：所有神职出局
        if len(alive_gods) == 0 and alive_werewolves > 0:
            return "狼人阵营胜利！所有神职已被淘汰。"
        
        # 狼人胜利条件2：所有平民出局
        if len(alive_villagers) == 0 and alive_werewolves > 0:
            return "狼人阵营胜利！所有平民已被淘汰。"
        
        # 狼人胜利条件3：屠边（狼人数量>=好人数量）
        if alive_werewolves >= alive_good:
            return "狼人阵营胜利！狼人数量已达到或超过好人数量（屠边）。"
        
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典（用于输出）"""
        return {
            "round_number": self.round_number,
            "phase": self.phase,
            "alive_players": [p.to_dict() for p in self.alive_players],
            "dead_players": [p.to_dict() for p in self.dead_players],
            "game_result": self.game_result
        }

