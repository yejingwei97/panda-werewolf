"""
投票阶段处理
"""
from typing import List, Dict, Any, Optional
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState, GameEvent
from panda_werewolf.ai.ai_player import AIPlayer
from panda_common.logger_config import logger


def format_player_id(player_id: int) -> str:
    """格式化玩家ID为显示名称"""
    return f"{player_id}号玩家"


class VotingPhase:
    """投票阶段"""
    
    def __init__(self, game_state: GameState, ai_players: Dict[int, AIPlayer], info_manager=None):
        self.game_state = game_state
        self.ai_players = ai_players
        self.info_manager = info_manager
    
    async def execute(self) -> Optional[Dict[str, Any]]:
        """
        执行投票阶段
        
        Returns:
            投票结果，包括被淘汰的玩家
        """
        logger.info(f"========== 第 {self.game_state.round_number} 轮 - 投票阶段 ==========")
        
        self.game_state.phase = "voting"
        
        # 获取存活玩家（白痴被投票后失去投票权，但仍然存活）
        # 在投票阶段，需要排除已经失去投票权的白痴
        alive_players = [p for p in self.game_state.alive_players 
                        if not (p.role.name == "白痴" and p.idiot_revealed)]
        if len(alive_players) <= 1:
            return None
        
        # 收集投票
        votes = {}
        for player in alive_players:
            ai_player = self.ai_players[player.player_id]
            target_id = await ai_player.make_vote(self.game_state)
            
            if target_id:
                votes[player.player_id] = target_id
                self.game_state.add_vote(player.player_id, target_id)
                player.add_vote(target_id, self.game_state.round_number)
                
                # 记录投票事件到游戏历史
                vote_event = GameEvent(
                    event_type="vote",
                    round_number=self.game_state.round_number,
                    phase="voting",
                    player_id=player.player_id,
                    content={"target_id": target_id}
                )
                self.game_state.add_event(vote_event)
                
                target_name = next((p.name for p in self.game_state.players 
                                   if p.player_id == target_id), "Unknown")
                logger.info(f"{format_player_id(player.player_id)} 投票给 {format_player_id(target_id)} ({target_name})")
        
        # 统计投票结果（考虑警长1.5票）
        vote_counts = self.game_state.get_voting_results()
        
        # 如果警长存活，给警长的投票加0.5票（1.5票）
        if self.game_state.sheriff_id:
            sheriff = next((p for p in self.game_state.players 
                          if p.player_id == self.game_state.sheriff_id and p.alive), None)
            if sheriff and sheriff.player_id in self.game_state.current_voting:
                sheriff_vote = self.game_state.current_voting[sheriff.player_id]
                vote_counts[sheriff_vote] = vote_counts.get(sheriff_vote, 0) + 0.5
                logger.info(f"警长 {format_player_id(self.game_state.sheriff_id)} 的投票算作1.5票")
        
        if not vote_counts:
            logger.info("无人投票，本轮无人被淘汰")
            return None
        
        # 找出得票最多的玩家（处理平票情况）
        max_votes = max(vote_counts.values())
        tied_players = [pid for pid, count in vote_counts.items() if count == max_votes]
        
        if len(tied_players) > 1:
            # 平票，随机选择一个（简化处理）
            import random
            eliminated_id = random.choice(tied_players)
            max_votes_display = f"{max_votes}" if isinstance(max_votes, int) else f"{max_votes:.1f}"
            logger.info(f"平票！{tied_players} 都获得 {max_votes_display} 票，随机淘汰 {format_player_id(eliminated_id)}")
        else:
            eliminated_id = tied_players[0]
        
        eliminated = next((p for p in self.game_state.players 
                          if p.player_id == eliminated_id), None)
        
        if eliminated:
            # 检查是否是白痴被投票（白痴被投票不会死亡，但失去投票权和发言权）
            is_idiot = eliminated.role.name == "白痴"
            
            if is_idiot and not eliminated.idiot_revealed:
                # 白痴发动技能：翻牌免死，失去投票权但保留发言权
                eliminated.idiot_revealed = True
                eliminated.idiot_can_speak = True  # 保留发言权
                # 注意：alive仍然为True，但失去了投票权（需要在投票时过滤）
                max_votes_display = f"{max_votes}" if isinstance(max_votes, int) else f"{max_votes:.1f}"
                event = GameEvent(
                    event_type="idiot_revealed",
                    round_number=self.game_state.round_number,
                    phase="voting",
                    player_id=eliminated_id,
                    content=f"白痴被投票淘汰（获得{max_votes_display}票），翻牌免死，失去投票权但保留发言权"
                )
                self.game_state.add_event(event)
                logger.info(f"白痴 {format_player_id(eliminated_id)} 被投票淘汰但翻牌免死，失去投票权但保留发言权")
                
                # 通过消息总线分发白痴翻牌事件
                if self.info_manager:
                    self.info_manager.god_role.announce_idiot_revealed(
                        eliminated_id, self.game_state.round_number
                    )
                
                # 白痴被投票后，不死亡但失去投票权，本轮投票结束，返回特殊结果
                return {
                    "eliminated_id": None,  # 没有人被淘汰
                    "idiot_revealed": eliminated_id,  # 白痴被投票但未死亡
                    "vote_counts": vote_counts,
                    "votes": votes,
                    "eliminated_name": eliminated.name
                }
            else:
                # 正常死亡
                # 检查是否是警长死亡
                was_sheriff = eliminated.is_sheriff
            eliminated.kill()
            
            max_votes_display = f"{max_votes}" if isinstance(max_votes, int) else f"{max_votes:.1f}"
            event = GameEvent(
                event_type="death",
                round_number=self.game_state.round_number,
                phase="voting",
                player_id=eliminated_id,
                content=f"被投票淘汰（获得{max_votes_display}票）"
            )
            self.game_state.add_event(event)
            
            # 广播死亡信息给所有玩家（公共信息）
            if self.info_manager:
                self.info_manager.god_role.announce_death_info(
                    player_id=eliminated_id,
                    player_name=eliminated.name,
                    role_name=eliminated.role.name,
                    votes_received=max_votes_display,
                    round_number=self.game_state.round_number
                )
            
            # 如果警长死亡，移交警徽
            if was_sheriff:
                await self._transfer_sheriff_badge(eliminated, "voting")
            
            # 处理特殊技能：猎人开枪、狼王开枪
            hunter_shot_target = None
            wolf_king_shot_target = None
            
            # 猎人：被投票放逐或夜间被狼人击杀可开枪（被女巫毒杀不能开枪）
            if eliminated.role.name == "猎人" and not eliminated.was_poisoned and not eliminated.hunter_shot_used:
                ai_player = self.ai_players[eliminated.player_id]
                shot_target = await ai_player.make_hunter_shot(self.game_state)
                if shot_target:
                    shot_player = next((p for p in self.game_state.players 
                                      if p.player_id == shot_target and p.alive), None)
                    if shot_player:
                        # 标记猎人已开枪
                        eliminated.hunter_shot_used = True
                        
                        # 检查是否射中狼王（可能触发连锁开枪）
                        is_shooting_wolf_king = shot_player.role.name == "狼王"
                        shot_player.kill()
                        hunter_shot_target = shot_target
                        
                        shot_event = GameEvent(
                            event_type="hunter_shot",
                            round_number=self.game_state.round_number,
                            phase="voting",
                            player_id=eliminated.player_id,
                            content=f"开枪带走了 {format_player_id(shot_target)}"
                        )
                        self.game_state.add_event(shot_event)
                        logger.info(f"猎人 {format_player_id(eliminated_id)} 开枪带走了 {format_player_id(shot_target)}")
                        
                        # 通过消息总线分发猎人开枪事件
                        if self.info_manager:
                            self.info_manager.god_role.announce_hunter_shot(
                                eliminated_id, shot_target, self.game_state.round_number
                            )
                        
                        # 如果射中狼王，狼王可以开枪
                        if is_shooting_wolf_king and not shot_player.was_poisoned and not shot_player.wolf_king_shot_used:
                            wolf_king_shot_target = await self._wolf_king_shot(shot_player)
            
            # 狼王：被投票放逐或被猎人开枪可开枪（被女巫毒杀不能开枪，自爆不能开枪）
            elif eliminated.role.name == "狼王" and not eliminated.was_poisoned and not eliminated.wolf_king_shot_used and not eliminated.is_suicide:
                wolf_king_shot_target = await self._wolf_king_shot(eliminated)
            
            result = {
                "eliminated_id": eliminated_id,
                "eliminated_name": eliminated.name,
                "vote_counts": vote_counts,
                "votes": votes,
                "hunter_shot": hunter_shot_target,
                "wolf_king_shot": wolf_king_shot_target
            }
            
            logger.info(f"投票结果：{format_player_id(eliminated_id)} ({eliminated.name}) 被投票淘汰（获得 {max_votes_display} 票）")
            
            # 使用信息管理系统分发投票结果
            if self.info_manager:
                self.info_manager.god_role.announce_vote_result(
                    eliminated_id=eliminated_id,
                    vote_counts=vote_counts,
                    round_number=self.game_state.round_number
                )
            
            return result
        
        # 使用信息管理系统分发投票结果（平票无人淘汰）
        if self.info_manager:
            self.info_manager.god_role.announce_vote_result(
                eliminated_id=None,
                vote_counts=vote_counts,
                round_number=self.game_state.round_number
            )
        
        return None
    
    async def _wolf_king_shot(self, wolf_king: Player) -> Optional[int]:
        """
        狼王开枪
        
        Args:
            wolf_king: 狼王玩家
        
        Returns:
            被射杀的玩家ID，如果没有射杀则返回None
        """
        ai_player = self.ai_players[wolf_king.player_id]
        shot_target = await ai_player.make_wolf_king_shot(self.game_state)
        
        if shot_target:
            shot_player = next((p for p in self.game_state.players 
                              if p.player_id == shot_target and p.alive), None)
            if shot_player:
                wolf_king.wolf_king_shot_used = True
                shot_player.kill()
                
                shot_event = GameEvent(
                    event_type="wolf_king_shot",
                    round_number=self.game_state.round_number,
                    phase="voting",
                    player_id=wolf_king.player_id,
                    content=f"开枪带走了 {format_player_id(shot_target)}"
                )
                self.game_state.add_event(shot_event)
                logger.info(f"狼王 {format_player_id(wolf_king.player_id)} 开枪带走了 {format_player_id(shot_target)}")
                
                # 通过消息总线分发狼王开枪事件
                if self.info_manager:
                    self.info_manager.god_role.announce_wolf_king_shot(
                        wolf_king.player_id, shot_target, self.game_state.round_number
                    )
                
                return shot_target
        
        return None
    
    async def _transfer_sheriff_badge(self, dead_sheriff: Player, death_phase: str):
        """
        处理警长死亡后的警徽转移
        
        Args:
            dead_sheriff: 死亡的警长
            death_phase: 死亡阶段（"night"或"voting"）
        """
        if not dead_sheriff.is_sheriff:
            return
        
        # 如果警长死亡，警徽移交给场上存活的好人玩家
        alive_good_players = [p for p in self.game_state.alive_players 
                             if p.role.team.value == "good" and p.player_id != dead_sheriff.player_id]
        
        if not alive_good_players:
            # 如果没有存活的好人，警徽消失
            logger.info(f"警长 {format_player_id(dead_sheriff.player_id)} 死亡，但场上没有存活的好人，警徽消失")
            dead_sheriff.is_sheriff = False
            self.game_state.sheriff_id = None
            
            event = GameEvent(
                event_type="sheriff_badge_lost",
                round_number=self.game_state.round_number,
                phase=death_phase,
                player_id=dead_sheriff.player_id,
                content="警长死亡且场上没有存活的好人，警徽消失"
            )
            self.game_state.add_event(event)
            return
        
        # 让AI选择一个好人接收警徽（通常是预言家或最可信的好人）
        # 简化处理：如果有预言家，优先给预言家；否则随机选择一个好人
        seers = [p for p in alive_good_players if p.role.name == "预言家"]
        if seers:
            new_sheriff = seers[0]
        else:
            # 随机选择一个好人（或者可以由死去的警长在遗言中指定）
            import random
            new_sheriff = random.choice(alive_good_players)
        
        # 移交警徽
        dead_sheriff.is_sheriff = False
        new_sheriff.is_sheriff = True
        self.game_state.sheriff_id = new_sheriff.player_id
        
        logger.info(f"警长 {format_player_id(dead_sheriff.player_id)} 死亡，警徽移交给 {format_player_id(new_sheriff.player_id)}")
        
        event = GameEvent(
            event_type="sheriff_badge_transferred",
            round_number=self.game_state.round_number,
            phase=death_phase,
            player_id=new_sheriff.player_id,
            content=f"警长 {format_player_id(dead_sheriff.player_id)} 死亡，警徽移交给 {format_player_id(new_sheriff.player_id)}"
        )
        self.game_state.add_event(event)

