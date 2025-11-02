"""
夜晚阶段处理
"""
from typing import List, Dict, Any
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState, GameEvent
from panda_werewolf.ai.ai_player import AIPlayer
from panda_common.logger_config import logger


def format_player_id(player_id: int) -> str:
    """格式化玩家ID为显示名称"""
    return f"{player_id}号玩家"


class NightPhase:
    """夜晚阶段"""
    
    def __init__(self, game_state: GameState, ai_players: Dict[int, AIPlayer]):
        self.game_state = game_state
        self.ai_players = ai_players
    
    async def execute(self) -> Dict[str, Any]:
        """
        执行夜晚阶段
        
        Returns:
            夜晚行动结果
        """
        logger.info(f"========== 第 {self.game_state.round_number} 轮 - 夜晚阶段 ==========")
        
        self.game_state.phase = "night"
        results = {
            "attacks": [],
            "checks": []
        }
        
        # 狼人攻击 - 所有狼人一起商量决定攻击目标
        werewolves = self.game_state.werewolves
        attack_target_id = None
        if werewolves:
            logger.info(f"狼人团队协商攻击目标（共有 {len(werewolves)} 个狼人）")
            
            # 初始化讨论记录（每轮开始时清空，只保留当前轮次的讨论）
            self.game_state.night_actions["werewolf_discussion"] = []
            
            # 第一轮讨论：每个狼人提出初始建议
            logger.info("========== 狼人团队第一轮讨论 ==========")
            first_round_discussions = []
            for werewolf in werewolves:
                ai_player = self.ai_players[werewolf.player_id]
                target_id, discussion = await ai_player.make_werewolf_discussion(self.game_state)
                
                discussion_record = {
                    "werewolf_id": werewolf.player_id,
                    "opinion": discussion,
                    "target_id": target_id
                }
                first_round_discussions.append(discussion_record)
                self.game_state.night_actions["werewolf_discussion"].append(discussion_record)
                
                target_display = format_player_id(target_id) if target_id else "未确定"
                logger.info(f"狼人 {format_player_id(werewolf.player_id)} 发言：{discussion}")
                if target_id:
                    logger.info(f"  → 建议攻击目标：{target_display}")
            
            # 第二轮讨论：基于第一轮的讨论结果，每个狼人进行回应和进一步讨论
            second_round_discussions = []  # 初始化为空列表，确保变量存在
            if len(werewolves) > 1:
                logger.info("========== 狼人团队第二轮讨论 ==========")
                for werewolf in werewolves:
                    ai_player = self.ai_players[werewolf.player_id]
                    # 传入第一轮的讨论结果，让AI基于此进行差异化分析
                    target_id, discussion = await ai_player.make_werewolf_discussion(
                        self.game_state,
                        discussion_round=2,
                        previous_discussions=first_round_discussions
                    )
                    
                    discussion_record = {
                        "werewolf_id": werewolf.player_id,
                        "opinion": discussion,
                        "target_id": target_id
                    }
                    second_round_discussions.append(discussion_record)
                    self.game_state.night_actions["werewolf_discussion"].append(discussion_record)
                    
                    target_display = format_player_id(target_id) if target_id else "未确定"
                    logger.info(f"狼人 {format_player_id(werewolf.player_id)} 发言：{discussion}")
                    if target_id:
                        logger.info(f"  → 建议攻击目标：{target_display}")
            
            # 最终投票：基于讨论结果，每个狼人做出最终投票
            logger.info("========== 狼人团队最终投票 ==========")
            
            # 先统计讨论中的建议分布（优先考虑讨论共识）
            discussion_suggestions = {}
            all_discussions = first_round_discussions.copy()
            # 合并第二轮讨论（如果有）
            if second_round_discussions:
                all_discussions.extend(second_round_discussions)
            
            for disc in all_discussions:
                target_id = disc.get("target_id")
                if target_id:
                    discussion_suggestions[target_id] = discussion_suggestions.get(target_id, 0) + 1
            
            # 如果有讨论共识（某个目标被至少一半的狼人建议），记录下来
            consensus_threshold = len(werewolves) // 2 + 1 if len(werewolves) > 1 else 1
            consensus_targets = [tid for tid, count in discussion_suggestions.items() 
                                if count >= consensus_threshold]
            
            if consensus_targets:
                logger.info(f"讨论中达成共识的目标：{', '.join([format_player_id(tid) for tid in consensus_targets])}（被{consensus_threshold}人以上建议）")
            
            werewolf_votes = {}
            werewolf_suggestions = []
            
            # 最终投票：让每个狼人基于讨论结果做出最终投票
            for werewolf in werewolves:
                ai_player = self.ai_players[werewolf.player_id]
                # 传递讨论历史和建议，让AI基于讨论结果投票
                target_id = await ai_player.make_werewolf_final_vote(
                    self.game_state, all_discussions, discussion_suggestions
                )
                
                if target_id:
                    target = next((p for p in self.game_state.players 
                                 if p.player_id == target_id), None)
                    if target and target.alive:
                        werewolf_votes[target_id] = werewolf_votes.get(target_id, 0) + 1
                        werewolf_suggestions.append({
                            "werewolf_id": werewolf.player_id,
                            "target_id": target_id
                        })
                        logger.info(f"狼人 {format_player_id(werewolf.player_id)} 最终投票：攻击 {format_player_id(target_id)}")
            
            # 统计投票，优先考虑讨论共识
            if werewolf_votes:
                max_votes = max(werewolf_votes.values())
                most_voted_targets = [tid for tid, votes in werewolf_votes.items() if votes == max_votes]
                
                # 如果投票结果中有讨论共识的目标，优先选择
                if consensus_targets:
                    # 检查投票结果中是否有共识目标
                    voted_consensus = [tid for tid in most_voted_targets if tid in consensus_targets]
                    if voted_consensus:
                        attack_target_id = voted_consensus[0]
                        logger.info(f"选择讨论共识目标：{format_player_id(attack_target_id)}")
                    else:
                        # 如果没有投票给共识目标，但讨论中有共识，优先考虑共识
                        if len(consensus_targets) == 1:
                            attack_target_id = consensus_targets[0]
                            logger.info(f"讨论中有明确共识，采用讨论建议：{format_player_id(attack_target_id)}（投票：{most_voted_targets}）")
                        else:
                            # 多个共识目标，使用投票结果
                            attack_target_id = most_voted_targets[0]
                else:
                    # 没有讨论共识，使用投票结果
                    attack_target_id = most_voted_targets[0]
                
                # 记录所有狼人的建议（记录所有狼人都参与攻击）
                for suggestion in werewolf_suggestions:
                    werewolf = next((p for p in werewolves if p.player_id == suggestion["werewolf_id"]), None)
                    if werewolf:
                        werewolf.add_night_action("attack", suggestion["target_id"])
                
                # 记录最终的攻击决定（以第一个狼人作为代表记录）
                if werewolves:
                    primary_werewolf = werewolves[0]
                    self.game_state.record_night_action(
                        primary_werewolf.player_id, "attack", attack_target_id
                    )
                    
                    # 记录狼人协商和攻击事件到游戏历史（供复盘使用）
                    # 记录协商过程（包含所有狼人的讨论和建议）
                    # 获取讨论记录
                    discussion_records = self.game_state.night_actions.get("werewolf_discussion", [])
                    discussion_event = GameEvent(
                        event_type="night_action",
                        round_number=self.game_state.round_number,
                        phase="night",
                        player_id=primary_werewolf.player_id,
                        content={
                            "action_type": "werewolf_discussion",
                            "werewolf_ids": [w.player_id for w in werewolves],
                            "discussions": discussion_records,  # 包含所有讨论内容
                            "suggestions": werewolf_suggestions,  # 最终投票建议
                            "final_target_id": attack_target_id
                        }
                    )
                    self.game_state.add_event(discussion_event)
                    
                    # 记录最终攻击决定（包含所有参与的狼人ID）
                    attack_event = GameEvent(
                        event_type="night_action",
                        round_number=self.game_state.round_number,
                        phase="night",
                        player_id=primary_werewolf.player_id,
                        content={
                            "action_type": "attack",
                            "target_id": attack_target_id,
                            "werewolf_ids": [w.player_id for w in werewolves]  # 记录所有参与的狼人
                        }
                    )
                    self.game_state.add_event(attack_event)
                    
                    results["attacks"].append({
                        "attacker_id": primary_werewolf.player_id,
                        "target_id": attack_target_id,
                        "werewolf_ids": [w.player_id for w in werewolves]
                    })
                    
                    # 显示得票信息（如果目标在投票结果中）
                    vote_info = ""
                    if attack_target_id in werewolf_votes:
                        vote_info = f"（得票：{werewolf_votes[attack_target_id]}/{len(werewolves)}）"
                    else:
                        vote_info = f"（讨论共识，投票：{list(werewolf_votes.keys())}）"
                    logger.info(f"狼人团队决定攻击 {format_player_id(attack_target_id)}{vote_info}")
        
        # 预言家查验
        seers = [p for p in self.game_state.alive_players 
                if p.role.name == "预言家"]
        if seers:
            seer = seers[0]
            ai_player = self.ai_players[seer.player_id]
            target_id = await ai_player.make_night_action(self.game_state, "check")
            
            if target_id:
                target = next((p for p in self.game_state.players 
                             if p.player_id == target_id), None)
                if target:
                    check_result = target.role.name
                    results["checks"].append({
                        "seer_id": seer.player_id,
                        "target_id": target_id,
                        "result": check_result
                    })
                    self.game_state.record_night_action(
                        seer.player_id, "check", target_id
                    )
                    seer.add_night_action("check", target_id, check_result)
                    
                    # 记录查验事件到游戏历史（供预言家记忆使用）
                    check_event = GameEvent(
                        event_type="night_action",
                        round_number=self.game_state.round_number,
                        phase="night",
                        player_id=seer.player_id,
                        content={
                            "action_type": "check",
                            "target_id": target_id,
                            "result": check_result
                        }
                    )
                    self.game_state.add_event(check_event)
                    
                    logger.info(f"预言家 {format_player_id(seer.player_id)} 查验 {format_player_id(target_id)}，结果：{check_result}")
        
        # 女巫行动
        # 游戏规则：女巫只有在还有解药的情况下，才能知道夜晚的刀口信息
        witches = [p for p in self.game_state.alive_players 
                  if p.role.name == "女巫"]
        if witches:
            witch = witches[0]
            ai_player = self.ai_players[witch.player_id]
            # 女巫可以选择救人或毒人
            # 如果女巫还有解药，她知道被攻击的目标；如果没有解药，不知道攻击目标
            attacked_target_for_witch = attack_target_id if witch.has_antidote else None
            witch_action = await ai_player.make_witch_action(
                self.game_state, attacked_target_for_witch, 
                witch.has_antidote, witch.has_poison
            )
            
            if witch_action:
                action_type = witch_action.get("action_type")
                
                if action_type == "save" and witch.has_antidote and attack_target_id:
                    # 使用解药救人
                    results["saves"] = results.get("saves", [])
                    results["saves"].append({
                        "witch_id": witch.player_id,
                        "target_id": attack_target_id
                    })
                    witch.has_antidote = False
                    self.game_state.record_night_action(
                        witch.player_id, "save", attack_target_id
                    )
                    witch.add_night_action("save", attack_target_id)
                    
                    save_event = GameEvent(
                        event_type="night_action",
                        round_number=self.game_state.round_number,
                        phase="night",
                        player_id=witch.player_id,
                        content={
                            "action_type": "save",
                            "target_id": attack_target_id
                        }
                    )
                    self.game_state.add_event(save_event)
                    logger.info(f"女巫 {format_player_id(witch.player_id)} 使用解药救了 {format_player_id(attack_target_id)}")
                
                elif action_type == "poison" and witch.has_poison:
                    # 使用毒药毒人
                    poison_target = witch_action.get("target_id")
                    if poison_target:
                        target = next((p for p in self.game_state.players 
                                     if p.player_id == poison_target and p.alive), None)
                        if target:
                            results["poisons"] = results.get("poisons", [])
                            results["poisons"].append({
                                "witch_id": witch.player_id,
                                "target_id": poison_target
                            })
                            witch.has_poison = False
                            self.game_state.record_night_action(
                                witch.player_id, "poison", poison_target
                            )
                            witch.add_night_action("poison", poison_target)
                            
                            poison_event = GameEvent(
                                event_type="night_action",
                                round_number=self.game_state.round_number,
                                phase="night",
                                player_id=witch.player_id,
                                content={
                                    "action_type": "poison",
                                    "target_id": poison_target
                                }
                            )
                            self.game_state.add_event(poison_event)
                            logger.info(f"女巫 {format_player_id(witch.player_id)} 使用毒药毒了 {format_player_id(poison_target)}")
        
        return results
    
    async def apply_night_results(self, results: Dict[str, Any]):
        """
        应用夜晚结果（执行攻击、救人、毒人）
        
        Args:
            results: 夜晚行动结果
        """
        # 先处理救人（解药可以救被攻击的玩家）
        saved_targets = set()
        if results.get("saves"):
            for save in results["saves"]:
                saved_targets.add(save["target_id"])
                logger.info(f"{format_player_id(save['target_id'])} 被女巫的解药救了")
        
        # 执行狼人攻击（如果没被救）
        if results.get("attacks"):
            for attack in results["attacks"]:
                target_id = attack["target_id"]
                if target_id not in saved_targets:  # 没有被救
                    target = next((p for p in self.game_state.players 
                                 if p.player_id == target_id), None)
                    if target and target.alive:
                        # 检查是否是警长死亡
                        was_sheriff = target.is_sheriff
                        target.kill()
                        event = GameEvent(
                            event_type="death",
                            round_number=self.game_state.round_number,
                            phase="night",
                            player_id=target.player_id,
                            content="被狼人攻击死亡"
                        )
                        self.game_state.add_event(event)
                        logger.info(f"{format_player_id(target.player_id)} 被狼人攻击死亡")
                        
                        # 如果警长死亡，移交警徽
                        if was_sheriff:
                            await self._transfer_sheriff_badge(target, "night")
        
        # 执行女巫毒药
        if results.get("poisons"):
            for poison in results["poisons"]:
                target = next((p for p in self.game_state.players 
                             if p.player_id == poison["target_id"]), None)
                if target and target.alive:
                    # 检查是否是警长死亡
                    was_sheriff = target.is_sheriff
                    target.kill("poison")  # 标记为被毒死
                    event = GameEvent(
                        event_type="death",
                        round_number=self.game_state.round_number,
                        phase="night",
                        player_id=target.player_id,
                        content="被女巫毒死"
                    )
                    self.game_state.add_event(event)
                    logger.info(f"{format_player_id(target.player_id)} 被女巫毒死")
                    
                    # 如果警长死亡，移交警徽
                    if was_sheriff:
                        await self._transfer_sheriff_badge(target, "night")
    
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

