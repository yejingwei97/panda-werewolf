"""
玩家记忆模块
为每个玩家维护独立的信息记忆库，支持AI推理使用
"""
from typing import List, Dict, Any, Optional
from panda_werewolf.models.player import Player
from panda_werewolf.core.info_permission import GameInfo, InfoVisibility
from panda_werewolf.core.message_bus import MessageBus, Message, MessageType, Subscriber
from panda_common.logger_config import logger


class PlayerMemory:
    """玩家记忆 - 存储和管理玩家的观察、分析和推理"""
    
    def __init__(self, player: Player, info_manager, message_bus: MessageBus = None):
        """
        初始化玩家记忆
        
        Args:
            player: 玩家对象
            info_manager: 信息管理器实例（保留用于向后兼容）
            message_bus: 消息总线实例（主要使用）
        """
        self.player = player
        self.info_manager = info_manager
        self.message_bus = message_bus
        
        # 记忆存储结构
        self.memory = {
            # 基础信息
            "events": [],              # 事件时间线（从info_manager拉取）
            "last_pull_timestamp": 0,  # 上次拉取信息的时间戳
            
            # 观察和记录
            "observations": [],        # 观察记录（AI生成）
            "role_claims": {},         # 身份声明记录 {player_id: [{"round": int, "claimed_role": str}]}
            "voting_history": [],      # 投票历史
            "speech_history": [],      # 发言历史（包括自己和他人）
            
            # 分析和推理
            "suspicions": {},          # 怀疑列表 {player_id: {"level": int, "reason": str}}
            "trust": {},              # 信任列表 {player_id: {"level": int, "reason": str}}
            "team_analysis": {},       # 阵营分析 {player_id: {"team": str, "confidence": float}}
            
            # 特殊信息（角色技能相关）
            "skill_results": [],       # 技能使用结果
            "private_info": [],        # 私有信息（如预言家验人结果）
            
            # 策略和计划
            "strategy": {},            # 当前策略
            "targets": {},            # 目标列表（投票、技能对象等）
        }
    
    def pull_latest_info(self) -> List[GameInfo]:
        """
        从消息总线拉取最新可见信息
        
        Returns:
            新拉取的信息列表（转换为GameInfo格式）
        """
        if self.message_bus:
            # 从消息总线获取消息
            messages = self.message_bus.get_messages_for_player(self.player)
            
            # 过滤出新消息（基于时间戳）
            new_messages = [
                msg for msg in messages
                if msg.timestamp > self.memory["last_pull_timestamp"]
            ]
            
            if new_messages:
                # 转换为GameInfo格式（用于向后兼容）
                new_info = [self._message_to_gameinfo(msg) for msg in new_messages]
                
                # 更新事件时间线
                self.memory["events"].extend(new_info)
                
                # 更新最后拉取时间戳
                self.memory["last_pull_timestamp"] = max(
                    msg.timestamp for msg in new_messages
                )
                
                # 自动分类和整理信息
                self._process_new_info(new_info)
                
                logger.debug(f"玩家 {self.player.player_id} 从消息总线拉取了 {len(new_info)} 条新信息")
            
            return new_info if new_messages else []
        else:
            # 向后兼容：从信息管理器拉取
            all_visible_info = self.info_manager.get_visible_info(self.player)
            new_info = [
                info for info in all_visible_info
                if info.timestamp > self.memory["last_pull_timestamp"]
            ]
            
            if new_info:
                self.memory["events"].extend(new_info)
                self.memory["last_pull_timestamp"] = max(
                    info.timestamp for info in new_info
                )
                self._process_new_info(new_info)
            
            return new_info
    
    def _message_to_gameinfo(self, message: Message) -> GameInfo:
        """将Message转换为GameInfo（用于向后兼容）"""
        # 映射可见性
        visibility_map = {
            "public": "PUBLIC",
            "team": "TEAM_WEREWOLF" if message.visibility_rules.get("team") == "evil" else "TEAM_GOOD",
            "role": "ROLE_SPECIFIC",
            "private": "PRIVATE",
            "god_only": "GOD_ONLY"
        }
        visibility_str = message.visibility_rules.get("visibility", "public")
        visibility = InfoVisibility[visibility_map.get(visibility_str, "PUBLIC")]
        
        # 映射信息类型
        info_type_map = {
            MessageType.GAME_START: "game_start",
            MessageType.ROUND_START: "round_start",
            MessageType.DEATH_ANNOUNCEMENT: "death_announcement",
            MessageType.DEATH_INFO: "death_info",
            MessageType.LAST_WORDS: "last_words",
            MessageType.SPEECH: "speech",
            MessageType.VOTE: "vote",
            MessageType.VOTE_RESULT: "vote_result",
            MessageType.SHERIFF_ELECTION: "sheriff_election",
            MessageType.SEER_RESULT: "seer_result",
            MessageType.WITCH_DEATH_INFO: "witch_death_info",
            MessageType.ROLE_ASSIGNMENT: "role_assignment",
            MessageType.WEREWOLF_DISCUSSION: "werewolf_discussion",
        }
        info_type = info_type_map.get(message.message_type, "unknown")
        
        return GameInfo(
            info_type=info_type,
            round_number=message.round_number,
            phase=message.phase,
            visibility=visibility,
            content=message.content,
            source=message.source,
            target_ids=message.visibility_rules.get("target_player_ids", []),
            allowed_roles=message.visibility_rules.get("allowed_roles", []),
            metadata=message.metadata
        )
    
    def _process_new_info(self, new_info: List[GameInfo]):
        """
        处理和分类新信息
        
        Args:
            new_info: 新信息列表
        """
        for info in new_info:
            # 发言记录
            if info.info_type == "speech":
                self.memory["speech_history"].append({
                    "round": info.round_number,
                    "player_id": info.content.get("player_id"),
                    "speech": info.content.get("speech"),
                    "order": info.content.get("speech_order")
                })
            
            # 投票记录
            elif info.info_type == "vote":
                self.memory["voting_history"].append({
                    "round": info.round_number,
                    "voter_id": info.content.get("voter_id"),
                    "target_id": info.content.get("target_id")
                })
            
            # 技能结果（预言家、女巫等）
            elif info.info_type in ["seer_result", "witch_death_info"]:
                self.memory["skill_results"].append({
                    "round": info.round_number,
                    "type": info.info_type,
                    "content": info.content
                })
                self.memory["private_info"].append(info)
    
    def add_observation(self, observation: str, round_number: int = None):
        """
        添加观察记录（AI生成的观察）
        
        Args:
            observation: 观察内容
            round_number: 轮次（默认当前轮次）
        """
        if round_number is None:
            round_number = self.info_manager.game_state.round_number
        
        self.memory["observations"].append({
            "round": round_number,
            "observation": observation,
            "timestamp": self._get_current_timestamp()
        })
    
    def update_suspicion(self, target_id: int, level: int, reason: str):
        """
        更新对某玩家的怀疑程度
        
        Args:
            target_id: 目标玩家ID
            level: 怀疑等级（1-10）
            reason: 理由
        """
        self.memory["suspicions"][target_id] = {
            "level": level,
            "reason": reason,
            "updated_at": self._get_current_timestamp()
        }
    
    def update_trust(self, target_id: int, level: int, reason: str):
        """
        更新对某玩家的信任程度
        
        Args:
            target_id: 目标玩家ID
            level: 信任等级（1-10）
            reason: 理由
        """
        self.memory["trust"][target_id] = {
            "level": level,
            "reason": reason,
            "updated_at": self._get_current_timestamp()
        }
    
    def record_role_claim(self, player_id: int, claimed_role: str, round_number: int = None):
        """
        记录身份声明
        
        Args:
            player_id: 玩家ID
            claimed_role: 声明的角色
            round_number: 轮次
        """
        if round_number is None:
            round_number = self.info_manager.game_state.round_number
        
        if player_id not in self.memory["role_claims"]:
            self.memory["role_claims"][player_id] = []
        
        self.memory["role_claims"][player_id].append({
            "round": round_number,
            "claimed_role": claimed_role,
            "timestamp": self._get_current_timestamp()
        })
    
    def update_team_analysis(self, player_id: int, team: str, confidence: float):
        """
        更新对某玩家的阵营分析
        
        Args:
            player_id: 玩家ID
            team: 阵营（"good"/"evil"）
            confidence: 置信度（0-1）
        """
        self.memory["team_analysis"][player_id] = {
            "team": team,
            "confidence": confidence,
            "updated_at": self._get_current_timestamp()
        }
    
    def get_context_for_decision(self, decision_type: str) -> Dict[str, Any]:
        """
        获取用于决策的上下文信息
        
        Args:
            decision_type: 决策类型（speech/vote/night_action等）
        
        Returns:
            上下文信息字典
        """
        # 先拉取最新信息
        self.pull_latest_info()
        
        current_round = self.info_manager.game_state.round_number
        
        # 基础上下文
        context = {
            "player_id": self.player.player_id,
            "role": self.player.role.name,
            "round_number": current_round,
            "decision_type": decision_type,
            
            # 当前游戏状态
            "alive_players": [p.player_id for p in self.info_manager.game_state.alive_players],
            "dead_players": [p.player_id for p in self.info_manager.game_state.dead_players],
            
            # 记忆摘要
            "recent_events": self._get_recent_events(rounds=2),
            "recent_speeches": self._get_recent_speeches(rounds=2),
            "voting_patterns": self._get_voting_patterns(),
            
            # 分析结果
            "suspicions": self.memory["suspicions"],
            "trust": self.memory["trust"],
            "team_analysis": self.memory["team_analysis"],
            "role_claims": self.memory["role_claims"],
        }
        
        # 根据决策类型添加特定信息
        if decision_type == "speech":
            context["my_previous_speeches"] = self._get_my_speeches()
            context["current_round_speeches"] = self._get_speeches_by_round(current_round)
        
        elif decision_type == "vote":
            context["vote_candidates"] = self._get_vote_candidates()
            context["my_voting_history"] = self._get_my_votes()
        
        elif decision_type in ["attack", "check", "witch_action"]:
            context["skill_results"] = self.memory["skill_results"]
            context["private_info"] = [info.to_dict() for info in self.memory["private_info"]]
        
        return context
    
    def get_summary(self, rounds: Optional[int] = None) -> str:
        """
        获取记忆摘要（用于生成prompt）
        
        Args:
            rounds: 回溯的轮次数（None表示全部）
        
        Returns:
            摘要文本
        """
        summary_parts = []
        
        # 1. 基本信息
        summary_parts.append(f"我是 {self.player.player_id}号玩家，角色：{self.player.role.name}")
        summary_parts.append(f"当前轮次：{self.info_manager.game_state.round_number}")
        
        # 2. 存活状态
        alive_count = len(self.info_manager.game_state.alive_players)
        dead_count = len(self.info_manager.game_state.dead_players)
        summary_parts.append(f"存活玩家：{alive_count}人，死亡：{dead_count}人")
        
        # 3. 最近事件
        recent_events = self._get_recent_events(rounds=rounds or 2)
        if recent_events:
            summary_parts.append("\n最近事件：")
            for event in recent_events[-5:]:  # 最多5条
                event_desc = self._format_event_for_summary(event)
                if event_desc:
                    summary_parts.append(f"  - {event_desc}")
        
        # 4. 技能结果（如果有）
        if self.memory["skill_results"]:
            summary_parts.append("\n我的技能结果：")
            for result in self.memory["skill_results"][-3:]:  # 最近3次
                summary_parts.append(f"  - 第{result['round']}轮：{result['content']}")
        
        # 5. 怀疑和信任
        if self.memory["suspicions"]:
            top_suspects = sorted(
                self.memory["suspicions"].items(),
                key=lambda x: x[1]["level"],
                reverse=True
            )[:3]
            summary_parts.append("\n最怀疑的玩家：")
            for player_id, data in top_suspects:
                summary_parts.append(f"  - {player_id}号：{data['reason']} (等级{data['level']})")
        
        if self.memory["trust"]:
            top_trusted = sorted(
                self.memory["trust"].items(),
                key=lambda x: x[1]["level"],
                reverse=True
            )[:3]
            summary_parts.append("\n最信任的玩家：")
            for player_id, data in top_trusted:
                summary_parts.append(f"  - {player_id}号：{data['reason']} (等级{data['level']})")
        
        return "\n".join(summary_parts)
    
    def _get_recent_events(self, rounds: int = 2) -> List[GameInfo]:
        """获取最近N轮的事件"""
        current_round = self.info_manager.game_state.round_number
        min_round = max(1, current_round - rounds + 1)
        
        return [
            event for event in self.memory["events"]
            if event.round_number >= min_round
        ]
    
    def _get_recent_speeches(self, rounds: int = 2) -> List[Dict]:
        """获取最近N轮的发言"""
        current_round = self.info_manager.game_state.round_number
        min_round = max(1, current_round - rounds + 1)
        
        return [
            speech for speech in self.memory["speech_history"]
            if speech["round"] >= min_round
        ]
    
    def _get_speeches_by_round(self, round_number: int) -> List[Dict]:
        """获取指定轮次的发言"""
        return [
            speech for speech in self.memory["speech_history"]
            if speech["round"] == round_number
        ]
    
    def _get_my_speeches(self) -> List[Dict]:
        """获取我的发言历史"""
        return [
            speech for speech in self.memory["speech_history"]
            if speech["player_id"] == self.player.player_id
        ]
    
    def _get_my_votes(self) -> List[Dict]:
        """获取我的投票历史"""
        return [
            vote for vote in self.memory["voting_history"]
            if vote["voter_id"] == self.player.player_id
        ]
    
    def _get_voting_patterns(self) -> Dict[int, List[int]]:
        """
        获取投票模式分析
        
        Returns:
            {voter_id: [target_ids]} - 每个玩家的投票目标列表
        """
        patterns = {}
        for vote in self.memory["voting_history"]:
            voter_id = vote["voter_id"]
            target_id = vote["target_id"]
            if voter_id not in patterns:
                patterns[voter_id] = []
            patterns[voter_id].append(target_id)
        return patterns
    
    def _get_vote_candidates(self) -> List[int]:
        """获取可投票的候选人"""
        return [
            p.player_id for p in self.info_manager.game_state.alive_players
            if p.player_id != self.player.player_id
        ]
    
    def _format_event_for_summary(self, event: GameInfo) -> Optional[str]:
        """格式化事件为摘要文本"""
        if event.info_type == "death_announcement":
            player_ids = event.content.get("player_ids", [])
            if player_ids:
                return f"第{event.round_number}轮：{','.join(map(str, player_ids))}号玩家死亡"
            else:
                return f"第{event.round_number}轮：平安夜"
        
        elif event.info_type == "vote_result":
            eliminated_id = event.content.get("eliminated_id")
            if eliminated_id:
                return f"第{event.round_number}轮：{eliminated_id}号玩家被投票淘汰"
        
        elif event.info_type == "sheriff_election":
            sheriff_id = event.content.get("sheriff_id")
            if sheriff_id:
                return f"第{event.round_number}轮：{sheriff_id}号玩家当选警长"
        
        return None
    
    def _get_current_timestamp(self) -> float:
        """获取当前时间戳"""
        import time
        return time.time()
    
    def clear(self):
        """清空记忆（游戏重置时使用）"""
        for key in self.memory:
            if isinstance(self.memory[key], list):
                self.memory[key].clear()
            elif isinstance(self.memory[key], dict):
                self.memory[key].clear()
        self.memory["last_pull_timestamp"] = 0
        logger.debug(f"玩家 {self.player.player_id} 的记忆已清空")
    
    def export_for_replay(self) -> Dict[str, Any]:
        """导出用于复盘的完整记忆"""
        return {
            "player_id": self.player.player_id,
            "role": self.player.role.name,
            "memory": {
                "observations": self.memory["observations"],
                "role_claims": self.memory["role_claims"],
                "suspicions": self.memory["suspicions"],
                "trust": self.memory["trust"],
                "team_analysis": self.memory["team_analysis"],
                "voting_history": self.memory["voting_history"],
                "speech_history": self.memory["speech_history"]
            }
        }

