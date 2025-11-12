"""
夜晚阶段处理
"""
from typing import List, Dict, Any
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState, GameEvent
from panda_werewolf.ai.ai_player import AIPlayer
from panda_werewolf.ai.prompts import PromptBuilder
from panda_common.logger_config import logger


def format_player_id(player_id: int) -> str:
    """格式化玩家ID为显示名称"""
    return f"{player_id}号玩家"


class NightPhase:
    """夜晚阶段"""
    
    def __init__(self, game_state: GameState, ai_players: Dict[int, AIPlayer], info_manager=None):
        """
        初始化夜晚阶段
        
        Args:
            game_state: 游戏状态
            ai_players: AI玩家字典
            info_manager: 信息管理器（可选，用于新的信息系统）
        """
        self.game_state = game_state
        self.ai_players = ai_players
        self.info_manager = info_manager
    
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
            
            # 一轮讨论：每个狼人依次发言，后发言的可以看到前面狼人的发言，可以进行归纳总结或质疑反驳
            logger.info("========== 狼人团队讨论 ==========")
            all_discussions = []
            
            # 按玩家ID排序，确保讨论顺序一致
            sorted_werewolves = sorted(werewolves, key=lambda w: w.player_id)
            
            for idx, werewolf in enumerate(sorted_werewolves):
                ai_player = self.ai_players[werewolf.player_id]
                # 前面的狼人已经发言，可以传递给后面的狼人
                previous_discussions = all_discussions.copy() if all_discussions else None
                
                # 打印第一个和第二个狼人的prompt（仅用于排查问题）
                if idx == 2:
                    prompt = PromptBuilder.build_night_action_prompt(
                        werewolf, self.game_state, "werewolf_discussion",
                        discussion_round=1,
                        previous_discussions=previous_discussions,
                        discussion_order=idx + 1,
                        total_werewolves=len(sorted_werewolves)
                    )
                    logger.info(f"\n{'='*80}\n[DEBUG] 第{self.game_state.round_number}轮夜晚 - 狼人讨论第{idx + 1}个发言 ({format_player_id(werewolf.player_id)}) 的Prompt:\n{'='*80}\n{prompt}\n{'='*80}\n")
                
                target_id, discussion = await ai_player.make_werewolf_discussion(
                    self.game_state,
                    discussion_round=1,
                    previous_discussions=previous_discussions,
                    discussion_order=idx + 1,
                    total_werewolves=len(sorted_werewolves)
                )
                
                discussion_record = {
                    "werewolf_id": werewolf.player_id,
                    "opinion": discussion,
                    "target_id": target_id
                }
                all_discussions.append(discussion_record)
                self.game_state.night_actions["werewolf_discussion"].append(discussion_record)
                
                target_display = format_player_id(target_id) if target_id else "未确定"
                logger.info(f"狼人 {format_player_id(werewolf.player_id)} 发言：{discussion}")
                if target_id:
                    logger.info(f"  → 建议攻击目标：{target_display}")
            
            # 最终投票：基于讨论结果，每个狼人做出最终投票
            logger.info("========== 狼人团队最终投票 ==========")
            
            # 先统计讨论中的建议分布（优先考虑讨论共识）
            discussion_suggestions = {}
            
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
                
                # ⚠️ 重要：优先考虑讨论共识，确保最终决策与讨论一致
                if consensus_targets:
                    # 检查投票结果中是否有共识目标
                    voted_consensus = [tid for tid in most_voted_targets if tid in consensus_targets]
                    if voted_consensus:
                        attack_target_id = voted_consensus[0]
                        logger.info(f"选择讨论共识目标：{format_player_id(attack_target_id)}")
                    else:
                        # ⚠️ 关键修复：如果没有投票给共识目标，但讨论中有明确共识，强制采用讨论共识
                        # 这确保最终决策与讨论内容一致，避免自刀等与讨论矛盾的情况
                        if len(consensus_targets) == 1:
                            attack_target_id = consensus_targets[0]
                            logger.warning(
                                f"⚠️ 讨论中有明确共识（{format_player_id(consensus_targets[0])}），"
                                f"但投票结果不一致（投票：{most_voted_targets}），"
                                f"强制采用讨论共识：{format_player_id(attack_target_id)}"
                            )
                        else:
                            # 多个共识目标，优先选择被最多人建议的共识目标
                            max_consensus_count = max(
                                discussion_suggestions.get(tid, 0) for tid in consensus_targets
                            )
                            best_consensus = [tid for tid in consensus_targets 
                                            if discussion_suggestions.get(tid, 0) == max_consensus_count]
                            attack_target_id = best_consensus[0]
                            logger.info(f"多个共识目标，选择被最多人建议的：{format_player_id(attack_target_id)}")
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
            # 打印预言家查验的prompt（仅用于排查问题）
            prompt = PromptBuilder.build_night_action_prompt(seer, self.game_state, "check")
            logger.info(f"\n{'='*80}\n[DEBUG] 第{self.game_state.round_number}轮夜晚 - 预言家 ({format_player_id(seer.player_id)}) 查验Prompt:\n{'='*80}\n{prompt}\n{'='*80}\n")
            target_id = await ai_player.make_night_action(self.game_state, "check")
            
            if target_id:
                target = next((p for p in self.game_state.players 
                             if p.player_id == target_id), None)
                if target:
                    # ⚠️ 重要：预言家验人只能知道好人/坏人，不能知道具体身份
                    # 根据阵营判断：好人阵营返回"好人"，狼人阵营返回"坏人"
                    from panda_werewolf.models.role import Team
                    if target.role.team == Team.GOOD:
                        check_result = "好人"
                    else:
                        check_result = "坏人"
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
        # 游戏规则：
        # 1. 女巫只有在还有解药的情况下，才能知道夜晚的刀口信息
        # 2. 首夜被刀可自救，之后不可自救
        # 3. 使用解药后，不再得知当晚刀口
        witches = [p for p in self.game_state.alive_players 
                  if p.role.name == "女巫"]
        if witches:
            witch = witches[0]
            ai_player = self.ai_players[witch.player_id]
            
            # 判断是否可以自救
            can_save_self = True  # 首夜可自救
            if witch.antidote_used_on_self:
                can_save_self = False  # 已对自己用过解药，不可再自救
            elif self.game_state.round_number > 1:
                can_save_self = False  # 首夜之后不可自救
            
            # 检查被攻击目标是否是女巫自己
            is_witch_attacked = (attack_target_id == witch.player_id)
            
            # 如果女巫还有解药，她知道被攻击的目标；如果没有解药，不知道攻击目标
            # 如果被攻击的是女巫自己且不能自救，也要告知女巫
            attacked_target_for_witch = None
            if witch.has_antidote:
                if is_witch_attacked and not can_save_self:
                    # 女巫被刀但不能自救，告知被刀信息但标记不能自救
                    attacked_target_for_witch = attack_target_id
                else:
                    attacked_target_for_witch = attack_target_id
            
            # 打印女巫行动的prompt（仅用于排查问题）
            prompt = PromptBuilder.build_witch_action_prompt(
                witch, self.game_state, attacked_target_for_witch,
                witch.has_antidote, witch.has_poison, can_save_self
            )
            logger.info(f"\n{'='*80}\n[DEBUG] 第{self.game_state.round_number}轮夜晚 - 女巫 ({format_player_id(witch.player_id)}) 行动Prompt:\n{'='*80}\n{prompt}\n{'='*80}\n")
            witch_action = await ai_player.make_witch_action(
                self.game_state, attacked_target_for_witch, 
                witch.has_antidote, witch.has_poison,
                can_save_self=can_save_self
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
                    
                    # 如果救的是自己，标记已对自己使用过解药
                    if attack_target_id == witch.player_id:
                        witch.antidote_used_on_self = True
                    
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
        
        # 使用新的信息管理系统分发夜晚信息
        if self.info_manager:
            # 构建完整的夜晚结果用于分发
            deaths = []
            
            # 收集所有死亡的玩家
            if results.get("attacks"):
                for attack in results["attacks"]:
                    target_id = attack["target_id"]
                    if target_id not in saved_targets:
                        deaths.append(target_id)
            
            if results.get("poisons"):
                for poison in results["poisons"]:
                    deaths.append(poison["target_id"])
            
            # 构建夜晚结果数据
            night_result_data = {
                "werewolf_target": results["attacks"][0]["target_id"] if results.get("attacks") else None,
                "deaths": deaths,
                "saved_player": list(saved_targets)[0] if saved_targets else None,
                "poisoned_player": results["poisons"][0]["target_id"] if results.get("poisons") else None,
                "seer_results": {}
            }
            
            # 添加预言家查验结果
            if results.get("checks"):
                for check in results["checks"]:
                    seer_id = check["seer_id"]
                    # ⚠️ 重要：check["result"] 已经是"好人"或"坏人"了，直接使用
                    night_result_data["seer_results"][seer_id] = {
                        "target_id": check["target_id"],
                        "result": check["result"]  # 已经是"好人"或"坏人"
                    }
            
            # 使用 GodRole 分发信息
            self.info_manager.god_role.announce_night_result(night_result_data)
            
            # 记录狼人讨论信息
            if results.get("attacks"):
                discussion_records = self.game_state.night_actions.get("werewolf_discussion", [])
                if discussion_records:
                    discussion_text = "\n".join([
                        f"{format_player_id(d['werewolf_id'])}: {d['opinion']}"
                        for d in discussion_records
                    ])
                    werewolf_votes = {w["werewolf_id"]: w.get("target_id") for w in discussion_records}
                    
                    self.info_manager.god_role.announce_werewolf_discussion(
                        round_number=self.game_state.round_number,
                        discussion=discussion_text,
                        votes=werewolf_votes
                    )
            
            # 所有玩家拉取最新信息
            from panda_werewolf.core.player_memory import PlayerMemory
            for ai_player in self.ai_players.values():
                if hasattr(ai_player, 'player_memory') and isinstance(ai_player.player_memory, PlayerMemory):
                    ai_player.player_memory.pull_latest_info()
    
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

