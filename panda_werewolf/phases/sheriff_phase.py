"""
警长竞选阶段
"""
from typing import List, Dict, Any, Optional
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState, GameEvent
from panda_werewolf.ai.ai_player import AIPlayer
from panda_werewolf.ai.prompts import PromptBuilder
from panda_werewolf.ai.decision_maker import DecisionMaker
from panda_common.logger_config import logger


def format_player_id(player_id: int) -> str:
    """格式化玩家ID为显示名称"""
    return f"{player_id}号玩家"


class SheriffPhase:
    """警长竞选阶段"""
    
    def __init__(self, game_state: GameState, ai_players: Dict[int, AIPlayer], info_manager=None):
        self.game_state = game_state
        self.ai_players = ai_players
        self.info_manager = info_manager
    
    async def execute(self) -> Optional[int]:
        """
        执行警长竞选
        
        Returns:
            警长玩家ID，如果没有选出警长返回None
        """
        logger.info("========== 警长竞选阶段 ==========")
        
        self.game_state.phase = "sheriff_election"
        alive_players = self.game_state.alive_players
        
        # 1. 竞选环节：玩家选择是否竞选警长
        candidates = []
        for player in alive_players:
            ai_player = self.ai_players[player.player_id]
            decision = await ai_player.decide_sheriff_candidacy(self.game_state)
            if decision:
                candidates.append(player.player_id)
                logger.info(f"{format_player_id(player.player_id)} ({player.name}) 选择竞选警长")
                event = GameEvent(
                    event_type="sheriff_candidate",
                    round_number=self.game_state.round_number,
                    phase="sheriff_election",
                    player_id=player.player_id,
                    content="竞选警长"
                )
                self.game_state.add_event(event)
        
        if not candidates:
            logger.info("无人竞选警长")
            return None
        
        logger.info(f"警长候选人：{', '.join([format_player_id(c) for c in candidates])}")
        
        # 2. 警上玩家发言环节（按顺序发言）
        logger.info("========== 警上发言环节 ==========")
        for idx, candidate_id in enumerate(candidates):
            candidate = next((p for p in alive_players if p.player_id == candidate_id), None)
            if candidate:
                ai_player = self.ai_players[candidate_id]
                # 打印第一个和第二个候选人的prompt（仅用于排查问题）
                if idx < 2:
                    prompt = PromptBuilder.build_sheriff_campaign_speech_prompt(
                        candidate, self.game_state, candidates, ai_player.player_memory
                    )
                    logger.info(f"\n{'='*80}\n[DEBUG] 警长竞选 - 第{idx + 1}个候选人 ({format_player_id(candidate_id)}) 的Prompt:\n{'='*80}\n{prompt}\n{'='*80}\n")
                # 警上玩家可以发言
                speech = await ai_player.generate_sheriff_campaign_speech(
                    self.game_state, candidates
                )
                logger.info(f"{format_player_id(candidate_id)} ({candidate.name}) 警上发言：\"{speech}\"")
                
                event = GameEvent(
                    event_type="sheriff_speech",
                    round_number=self.game_state.round_number,
                    phase="sheriff_election",
                    player_id=candidate_id,
                    content=speech
                )
                self.game_state.add_event(event)
                
                # 【关键修复】使用信息管理系统分发警上发言
                if self.info_manager:
                    self.info_manager.god_role.announce_speech(
                        player_id=candidate_id,
                        speech=speech,
                        round_number=self.game_state.round_number,
                        speech_order=idx + 1
                    )
                    
                    # 所有玩家拉取最新信息（这样后面的候选人能看到前面的发言）
                    from panda_werewolf.core.player_memory import PlayerMemory
                    for ai_p in self.ai_players.values():
                        if hasattr(ai_p, 'player_memory') and isinstance(ai_p.player_memory, PlayerMemory):
                            ai_p.player_memory.pull_latest_info()
        
        # 3. 退水环节：警上玩家可以选择退水（退出竞选）
        logger.info("========== 退水环节 ==========")
        final_candidates = []
        for candidate_id in candidates:
            candidate = next((p for p in alive_players if p.player_id == candidate_id), None)
            if candidate:
                ai_player = self.ai_players[candidate_id]
                should_withdraw = await ai_player.decide_sheriff_withdraw(
                    self.game_state, candidates
                )
                if not should_withdraw:
                    final_candidates.append(candidate_id)
                    logger.info(f"{format_player_id(candidate_id)} ({candidate.name}) 继续竞选")
                else:
                    logger.info(f"{format_player_id(candidate_id)} ({candidate.name}) 退水（退出竞选）")
        
        if not final_candidates:
            logger.info("所有候选人退水，本局无警长")
            return None
        
        candidates = final_candidates
        logger.info(f"最终警长候选人：{', '.join([format_player_id(c) for c in candidates])}")
        
        # 4. 投票环节：只有警下玩家（非候选人）投票选警长
        if len(candidates) == 1:
            # 只有一个人竞选，直接当选
            sheriff_id = candidates[0]
            logger.info(f"只有一人竞选，{format_player_id(sheriff_id)} 自动当选警长")
        else:
            # 多人竞选，进行投票
            # ⚠️ 重要规则：只有警下玩家（非候选人）有投票权
            non_candidates = [p for p in alive_players if p.player_id not in candidates]
            
            if not non_candidates:
                # 如果所有人都上警了（理论上不应该发生，但需要处理）
                logger.warning("所有玩家都上警了，随机选择一名候选人")
                import random
                sheriff_id = random.choice(candidates)
                # 所有人都上警，直接返回选出的警长，不需要投票统计
                votes = {}  # 初始化为空，避免后续代码出错
            else:
                votes = {}
                logger.info(f"警下玩家（有投票权）：{', '.join([format_player_id(p.player_id) for p in non_candidates])}")
                for player in non_candidates:
                    ai_player = self.ai_players[player.player_id]
                    target_id = await ai_player.vote_for_sheriff(self.game_state, candidates)
                    if target_id and target_id in candidates:
                        votes[player.player_id] = target_id
                        event = GameEvent(
                            event_type="sheriff_vote",
                            round_number=self.game_state.round_number,
                            phase="sheriff_election",
                            player_id=player.player_id,
                            content={"target_id": target_id}
                        )
                        self.game_state.add_event(event)
                        logger.info(f"{format_player_id(player.player_id)} 投票给 {format_player_id(target_id)}")
            
            # 统计投票结果（只有在有投票的情况下才统计）
            vote_counts = {}
            for target_id in votes.values():
                vote_counts[target_id] = vote_counts.get(target_id, 0) + 1
            
            if vote_counts:
                max_votes = max(vote_counts.values())
                winners = [pid for pid, count in vote_counts.items() if count == max_votes]
                
                if len(winners) == 1:
                    sheriff_id = winners[0]
                else:
                    # 平票，随机选择一个
                    import random
                    sheriff_id = random.choice(winners)
                    logger.info(f"平票！{winners} 都获得 {max_votes} 票，随机选择 {format_player_id(sheriff_id)}")
            else:
                # 无人投票，随机选择一个候选人
                import random
                sheriff_id = random.choice(candidates)
                logger.info(f"无人投票，随机选择 {format_player_id(sheriff_id)} 为警长")
        
        # 设置警长
        sheriff = next((p for p in self.game_state.players if p.player_id == sheriff_id), None)
        if sheriff:
            sheriff.is_sheriff = True
            self.game_state.sheriff_id = sheriff_id
            self.game_state.sheriff_election_done = True
            
            event = GameEvent(
                event_type="sheriff_elected",
                round_number=self.game_state.round_number,
                phase="sheriff_election",
                player_id=sheriff_id,
                content="当选警长"
            )
            self.game_state.add_event(event)
            
            logger.info(f"{format_player_id(sheriff_id)} ({sheriff.name}) 当选警长")
        
            # 记录警长竞选结果播报事件到游戏历史（用于复盘）
            announcement_text = f"[上帝播报] {format_player_id(sheriff_id)} ({sheriff.name}) 当选警长"
            announcement_event = GameEvent(
                event_type="sheriff_election_announcement",
                round_number=self.game_state.round_number,
                phase="sheriff_election",
                player_id=sheriff_id,
                content=announcement_text
            )
            self.game_state.add_event(announcement_event)
        
        # 使用信息管理系统分发警长竞选结果
        if self.info_manager:
            # candidates 已经是 player_id 列表了
            self.info_manager.god_role.announce_sheriff_election(
                sheriff_id=sheriff_id,
                candidates=candidates,
                round_number=self.game_state.round_number
            )
        
        return sheriff_id

