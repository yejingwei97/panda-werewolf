"""
对局信息管理模块
作为游戏信息的中心仓库，管理所有信息的存储、查询和权限
"""
from typing import List, Dict, Any, Optional
from panda_werewolf.core.game_state import GameState
from panda_werewolf.core.info_permission import (
    GameInfo, InfoVisibility, InfoPermission
)
from panda_werewolf.models.player import Player
from panda_common.logger_config import logger


class GameInfoManager:
    """对局信息管理器"""
    
    def __init__(self, game_state: GameState):
        """
        初始化信息管理器
        
        Args:
            game_state: 游戏状态对象
        """
        self.game_state = game_state
        
        # 信息存储（按可见性分层）
        self.info_storage: Dict[str, List[GameInfo]] = {
            "public": [],           # 公开信息
            "team_werewolf": [],    # 狼人阵营信息
            "team_good": [],        # 好人阵营信息
            "role_specific": [],    # 角色专属信息
            "private": [],          # 私有信息
            "god_only": []          # 上帝视角信息
        }
        
        # 按玩家ID索引的信息（用于快速查询）
        self.player_info_index: Dict[int, List[str]] = {}  # {player_id: [info_id, ...]}
        
        # 按轮次索引的信息
        self.round_info_index: Dict[int, List[str]] = {}  # {round_number: [info_id, ...]}
        
        # 所有信息的快速查找表
        self.info_by_id: Dict[str, GameInfo] = {}
        
        # 初始化上帝角色（延迟导入避免循环依赖）
        self.god_role = None
    
    def set_god_role(self, god_role):
        """设置上帝角色（在GodRole创建后调用）"""
        self.god_role = god_role
    
    def add_info(self, info: GameInfo):
        """
        添加信息到对应的存储层
        
        Args:
            info: 信息对象
        """
        # 根据可见性分类存储
        visibility_key = self._get_visibility_key(info.visibility)
        self.info_storage[visibility_key].append(info)
        
        # 添加到快速查找表
        self.info_by_id[info.info_id] = info
        
        # 更新轮次索引
        if info.round_number not in self.round_info_index:
            self.round_info_index[info.round_number] = []
        self.round_info_index[info.round_number].append(info.info_id)
        
        # 更新玩家索引（针对私有信息）
        if info.visibility == InfoVisibility.PRIVATE:
            for player_id in info.target_ids:
                if player_id not in self.player_info_index:
                    self.player_info_index[player_id] = []
                self.player_info_index[player_id].append(info.info_id)
        
        logger.debug(f"添加信息: {info.info_type} (可见性: {info.visibility.value})")
    
    def _get_visibility_key(self, visibility: InfoVisibility) -> str:
        """获取可见性对应的存储键"""
        mapping = {
            InfoVisibility.PUBLIC: "public",
            InfoVisibility.TEAM_WEREWOLF: "team_werewolf",
            InfoVisibility.TEAM_GOOD: "team_good",
            InfoVisibility.ROLE_SPECIFIC: "role_specific",
            InfoVisibility.PRIVATE: "private",
            InfoVisibility.GOD_ONLY: "god_only"
        }
        return mapping.get(visibility, "public")
    
    def get_visible_info(self, 
                        player: Player,
                        info_type: Optional[str] = None,
                        round_number: Optional[int] = None,
                        phase: Optional[str] = None) -> List[GameInfo]:
        """
        获取玩家可见的信息（根据权限过滤）
        
        Args:
            player: 玩家对象
            info_type: 信息类型过滤（可选）
            round_number: 轮次过滤（可选）
            phase: 阶段过滤（可选）
        
        Returns:
            过滤后的信息列表
        """
        # 收集所有可能可见的信息
        candidate_info = []
        
        # 公开信息总是可见
        candidate_info.extend(self.info_storage["public"])
        
        # 根据阵营添加
        from panda_werewolf.models.role import Team
        if player.role.team == Team.EVIL:
            candidate_info.extend(self.info_storage["team_werewolf"])
        elif player.role.team == Team.GOOD:
            candidate_info.extend(self.info_storage["team_good"])
        
        # 角色专属信息
        candidate_info.extend([
            info for info in self.info_storage["role_specific"]
            if player.role.name in info.allowed_roles
        ])
        
        # 私有信息
        if player.player_id in self.player_info_index:
            for info_id in self.player_info_index[player.player_id]:
                if info_id in self.info_by_id:
                    candidate_info.append(self.info_by_id[info_id])
        
        # 进行权限验证（双重保险）
        visible_info = InfoPermission.filter_info_list(player, candidate_info)
        
        # 应用额外的过滤条件
        if info_type:
            visible_info = [info for info in visible_info if info.info_type == info_type]
        
        if round_number is not None:
            visible_info = [info for info in visible_info if info.round_number == round_number]
        
        if phase:
            visible_info = [info for info in visible_info if info.phase == phase]
        
        # 按时间戳排序
        visible_info.sort(key=lambda x: x.timestamp)
        
        return visible_info
    
    def get_info_by_round(self, round_number: int, player: Optional[Player] = None) -> List[GameInfo]:
        """
        获取某轮次的信息
        
        Args:
            round_number: 轮次
            player: 玩家对象（如果提供，则进行权限过滤）
        
        Returns:
            信息列表
        """
        if round_number not in self.round_info_index:
            return []
        
        info_ids = self.round_info_index[round_number]
        info_list = [self.info_by_id[info_id] for info_id in info_ids if info_id in self.info_by_id]
        
        # 如果提供了玩家，进行权限过滤
        if player:
            info_list = InfoPermission.filter_info_list(player, info_list)
        
        info_list.sort(key=lambda x: x.timestamp)
        return info_list
    
    def get_god_view_info(self, 
                          info_type: Optional[str] = None,
                          round_number: Optional[int] = None) -> List[GameInfo]:
        """
        获取上帝视角信息（用于复盘和调试）
        
        Args:
            info_type: 信息类型过滤（可选）
            round_number: 轮次过滤（可选）
        
        Returns:
            所有信息（不进行权限过滤）
        """
        all_info = []
        for info_list in self.info_storage.values():
            all_info.extend(info_list)
        
        # 应用过滤条件
        if info_type:
            all_info = [info for info in all_info if info.info_type == info_type]
        
        if round_number is not None:
            all_info = [info for info in all_info if info.round_number == round_number]
        
        all_info.sort(key=lambda x: x.timestamp)
        return all_info
    
    def query_info(self,
                   player: Player,
                   query_params: Dict[str, Any]) -> List[GameInfo]:
        """
        查询特定条件的信息
        
        Args:
            player: 玩家对象（用于权限过滤）
            query_params: 查询参数
                - info_type: 信息类型
                - round_start: 起始轮次
                - round_end: 结束轮次
                - phase: 阶段
                - player_id: 涉及的玩家ID
        
        Returns:
            符合条件的信息列表
        """
        # 先获取玩家可见的所有信息
        result = self.get_visible_info(player)
        
        # 应用查询过滤
        if "info_type" in query_params:
            result = [info for info in result if info.info_type == query_params["info_type"]]
        
        if "round_start" in query_params:
            result = [info for info in result if info.round_number >= query_params["round_start"]]
        
        if "round_end" in query_params:
            result = [info for info in result if info.round_number <= query_params["round_end"]]
        
        if "phase" in query_params:
            result = [info for info in result if info.phase == query_params["phase"]]
        
        if "player_id" in query_params:
            player_id = query_params["player_id"]
            result = [
                info for info in result
                if (player_id in info.target_ids or 
                    info.content.get("player_id") == player_id or
                    player_id in info.content.get("player_ids", []))
            ]
        
        return result
    
    def get_latest_info(self, 
                       player: Player, 
                       info_type: Optional[str] = None,
                       limit: int = 10) -> List[GameInfo]:
        """
        获取最新的信息
        
        Args:
            player: 玩家对象
            info_type: 信息类型过滤（可选）
            limit: 返回数量限制
        
        Returns:
            最新的信息列表
        """
        visible_info = self.get_visible_info(player, info_type=info_type)
        # 按时间戳降序排序
        visible_info.sort(key=lambda x: x.timestamp, reverse=True)
        return visible_info[:limit]
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取信息统计
        
        Returns:
            统计信息
        """
        total_count = sum(len(info_list) for info_list in self.info_storage.values())
        
        return {
            "total_info_count": total_count,
            "by_visibility": {
                key: len(info_list) 
                for key, info_list in self.info_storage.items()
            },
            "by_round": {
                round_num: len(info_ids)
                for round_num, info_ids in self.round_info_index.items()
            },
            "indexed_players": len(self.player_info_index)
        }
    
    def export_for_replay(self) -> Dict[str, Any]:
        """
        导出用于复盘的完整信息
        
        Returns:
            包含所有信息的字典
        """
        return {
            "info_storage": {
                key: [info.to_dict() for info in info_list]
                for key, info_list in self.info_storage.items()
            },
            "statistics": self.get_statistics()
        }
    
    def clear(self):
        """清空所有信息（游戏重置时使用）"""
        for key in self.info_storage:
            self.info_storage[key].clear()
        self.player_info_index.clear()
        self.round_info_index.clear()
        self.info_by_id.clear()
        logger.info("信息管理器已清空")

