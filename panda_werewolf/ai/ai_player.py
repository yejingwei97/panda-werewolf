"""
AI玩家核心类
"""
from typing import Optional, List, Dict, Any, Tuple
import asyncio
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState
from panda_werewolf.services.llm_service import WerewolfLLMService
from panda_werewolf.ai.prompt_builder import PromptBuilder
from panda_werewolf.ai.decision_maker import DecisionMaker
from panda_common.logger_config import logger


class AIPlayer:
    """AI玩家 - 封装玩家和AI能力的结合"""
    
    def __init__(self, player: Player):
        self.player = player
        # 为每个玩家分配不同的API key
        self.llm_service = WerewolfLLMService(player_id=player.player_id)
        self.memory = {
            "suspicious_list": [],  # 怀疑列表
            "trusted_list": [],     # 信任列表
            "night_info": {}        # 夜晚获得的信息
        }
    
    async def generate_speech(self, game_state: GameState, 
                            speech_order: int,
                            current_round_speeches: List[Dict] = None) -> str:
        """
        生成发言
        
        Args:
            game_state: 游戏状态
            speech_order: 发言顺序
            current_round_speeches: 当前轮次中已经发言的内容列表
        
        Returns:
            发言内容
        """
        try:
            prompt = PromptBuilder.build_speech_prompt(
                self.player, game_state, speech_order, current_round_speeches
            )
            
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=0.8)
            
            # 清理响应（移除可能的前缀）
            speech = response.strip()
            for prefix in ["我认为", "我的发言是", "我想说", "：", ":"]:
                if speech.startswith(prefix):
                    speech = speech[len(prefix):].strip()
            
            # 不在生成时截断发言，完整保存（显示时可以截断）
            # 注意：AI应自主控制发言长度在500字以内
            
            return speech if speech else "我没有更多要说的。"
        
        except Exception as e:
            logger.error(f"Player {self.player.player_id} 生成发言失败: {str(e)}")
            return "我需要更多时间思考。"
    
    async def make_night_action(self, game_state: GameState, 
                                action_type: str) -> Optional[int]:
        """
        做出夜晚行动决策
        
        Args:
            game_state: 游戏状态
            action_type: 行动类型（attack/check）
        
        Returns:
            目标玩家ID
        """
        try:
            prompt = PromptBuilder.build_night_action_prompt(
                self.player, game_state, action_type
            )
            
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=0.6)
            
            target_id = DecisionMaker.parse_night_action(
                response, game_state, action_type
            )
            
            if target_id is None:
                # 如果解析失败，随机选择一个（fallback）
                alive_targets = [p for p in game_state.alive_players 
                               if p.player_id != self.player.player_id]
                if alive_targets:
                    import random
                    target_id = random.choice(alive_targets).player_id
            
            return target_id
        
        except Exception as e:
            logger.error(f"{self.player.get_display_name()} 夜晚行动失败: {str(e)}")
    
    async def make_werewolf_discussion(self, game_state: GameState, 
                                      discussion_round: int = 1,
                                      previous_discussions: List[Dict] = None) -> Tuple[Optional[int], str]:
        """
        狼人参与团队讨论
        
        Args:
            game_state: 游戏状态
            discussion_round: 讨论轮次（1=第一轮，2=第二轮）
            previous_discussions: 前置讨论结果（第二轮讨论时需要）
            
        Returns:
            (目标玩家ID, 讨论发言内容)
        """
        try:
            prompt = PromptBuilder.build_night_action_prompt(
                self.player, game_state, "werewolf_discussion",
                discussion_round=discussion_round,
                previous_discussions=previous_discussions
            )
            
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=0.8)
            
            discussion = response.strip()
            
            # 从讨论中提取目标ID（如果提到的话）
            target_id = None
            # 尝试从讨论中提取数字（可能是玩家ID）
            import re
            # 查找"X号玩家"或"Player X"的模式，特别注意"自刀"、"刀自己"等表述
            # 先检查是否有明确的"自刀"表述
            self_attack_keywords = ["自刀", "刀自己", f"刀{self.player.player_id}号", f"攻击自己", f"攻击{self.player.player_id}"]
            is_self_attack = any(keyword in discussion for keyword in self_attack_keywords)
            
            if is_self_attack:
                # 明确的自刀表述，允许自刀
                target_id = self.player.player_id
                logger.info(f"{self.player.get_display_name()} 在讨论中建议自刀（战术）")
            else:
                # 查找"X号玩家"或"Player X"的模式
                matches = re.findall(r'(\d+)号玩家|Player\s*(\d+)', discussion)
                if matches:
                    # 取第一个匹配的玩家ID
                    for match in matches:
                        potential_id = int(match[0] or match[1])
                        # 如果是自己，需要检查是否有合理的自刀理由
                        if potential_id == self.player.player_id:
                            # 检查理由是否与自刀相关（如果理由不相关，可能是错误）
                            # 如果AI明确说了"我建议刀X号"且X是自己，则认为是自刀
                            if re.search(rf'建议.*刀.*{self.player.player_id}[号]|建议.*攻击.*{self.player.player_id}[号]', discussion):
                                target_id = self.player.player_id
                                logger.info(f"{self.player.get_display_name()} 在讨论中建议自刀")
                            break
                        # 验证：必须是存活的好人
                        target = next((p for p in game_state.alive_players 
                                      if p.player_id == potential_id and 
                                      p.role.team.value == "good"), None)
                        if target:
                            target_id = potential_id
                            break
            
            # 如果没有找到明确的玩家ID，尝试用JSON解析（如果AI返回了JSON）
            if target_id is None:
                try:
                    import json
                    # 尝试提取JSON部分
                    json_match = re.search(r'\{[^}]+\}', discussion)
                    if json_match:
                        json_data = json.loads(json_match.group())
                        if "target_id" in json_data:
                            potential_id = json_data["target_id"]
                            # 允许自刀
                            if potential_id == self.player.player_id:
                                target_id = self.player.player_id
                                logger.info(f"{self.player.get_display_name()} 在讨论中建议自刀（从JSON提取）")
                            else:
                                target = next((p for p in game_state.alive_players 
                                              if p.player_id == potential_id and 
                                              p.role.team.value == "good"), None)
                                if target:
                                    target_id = potential_id
                except:
                    pass
            
            # 限制讨论长度
            if len(discussion) > 300:
                discussion = discussion[:300] + "..."
            
            return target_id, discussion
        
        except Exception as e:
            logger.error(f"{self.player.get_display_name()} 参与讨论失败: {str(e)}")
            return None, "我需要更多时间思考。"
    
    async def make_werewolf_final_vote(self, game_state: GameState,
                                      discussion_history: List[Dict],
                                      discussion_suggestions: Dict[int, int]) -> Optional[int]:
        """
        狼人最终投票：基于讨论结果做出最终投票
        
        Args:
            game_state: 游戏状态
            discussion_history: 讨论历史记录
            discussion_suggestions: 讨论建议统计 {target_id: count}
        
        Returns:
            最终投票的目标ID
        """
        try:
            # 优先使用自己在讨论中建议的目标
            my_suggestions = [d for d in discussion_history 
                            if d.get("werewolf_id") == self.player.player_id and d.get("target_id")]
            if my_suggestions:
                # 使用自己最近一次讨论中的建议
                latest_suggestion = my_suggestions[-1]
                target_id = latest_suggestion.get("target_id")
                if target_id:
                    # 允许自刀
                    if target_id == self.player.player_id:
                        # 自刀是允许的战术
                        logger.info(f"{self.player.get_display_name()} 最终投票选择自刀（基于讨论建议）")
                        return target_id
                    else:
                        target = next((p for p in game_state.alive_players 
                                     if p.player_id == target_id and p.alive and
                                     p.role.team.value == "good"), None)
                        if target:
                            return target_id
            
            # 如果没有明确建议，基于讨论共识和AI决策
            prompt = PromptBuilder.build_werewolf_final_vote_prompt(
                self.player, game_state, discussion_history, discussion_suggestions
            )
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=0.6)
            
            target_id = DecisionMaker.parse_night_action(response, game_state, "attack")
            
            # 验证最终投票目标：允许自刀，但必须是存活的
            if target_id == self.player.player_id:
                # 自刀是允许的战术
                logger.info(f"{self.player.get_display_name()} 最终投票选择自刀")
                return target_id
            elif target_id:
                target = next((p for p in game_state.alive_players 
                             if p.player_id == target_id and p.alive and
                             p.role.team.value == "good"), None)
                if target:
                    return target_id
                else:
                    target_id = None
            
            if target_id is None:
                # 如果解析失败，优先选择讨论中被最多人建议的目标（排除队友，但允许自刀）
                if discussion_suggestions:
                    valid_suggestions = {tid: count for tid, count in discussion_suggestions.items()
                                       # 允许自刀，但不能是队友
                                       if (tid == self.player.player_id or 
                                           any(p.player_id == tid and p.alive and p.role.team.value == "good"
                                               for p in game_state.alive_players))}
                    if valid_suggestions:
                        max_count = max(valid_suggestions.values())
                        most_suggested = [tid for tid, count in valid_suggestions.items() 
                                        if count == max_count]
                        if most_suggested:
                            target_id = most_suggested[0]
            
            return target_id
            
        except Exception as e:
            logger.error(f"{self.player.get_display_name()} 最终投票失败: {str(e)}")
            # Fallback: 使用讨论中被最多人建议的目标
            if discussion_suggestions:
                max_count = max(discussion_suggestions.values())
                most_suggested = [tid for tid, count in discussion_suggestions.items() 
                                if count == max_count]
                if most_suggested:
                    return most_suggested[0]
            return None
    
    async def make_vote(self, game_state: GameState) -> Optional[int]:
        """
        做出投票决策
        
        Args:
            game_state: 游戏状态
        
        Returns:
            投票目标玩家ID
        """
        try:
            prompt = PromptBuilder.build_vote_prompt(self.player, game_state)
            
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=0.6)
            
            target_id = DecisionMaker.parse_vote(response, game_state)
            
            if target_id is None:
                # 如果解析失败，使用怀疑列表或随机选择
                if self.memory["suspicious_list"]:
                    # 从怀疑列表中选择
                    suspicious = [p for p in game_state.alive_players 
                                 if p.player_id in self.memory["suspicious_list"]]
                    if suspicious:
                        target_id = suspicious[0].player_id
                
                if target_id is None:
                    # 随机选择（不包括自己）
                    alive_targets = [p for p in game_state.alive_players 
                                   if p.player_id != self.player.player_id]
                    if alive_targets:
                        import random
                        target_id = random.choice(alive_targets).player_id
            
            return target_id
        
        except Exception as e:
            logger.error(f"Player {self.player.player_id} 投票失败: {str(e)}")
            # Fallback: 随机选择
            alive_targets = [p for p in game_state.alive_players 
                           if p.player_id != self.player.player_id]
            if alive_targets:
                import random
                return random.choice(alive_targets).player_id
            return None
    
    def update_memory(self, event_type: str, content: Any):
        """
        更新记忆
        
        Args:
            event_type: 事件类型
            content: 事件内容
        """
        # 这里可以实现更复杂的记忆更新逻辑
        pass
    
    async def decide_sheriff_candidacy(self, game_state: GameState) -> bool:
        """
        决定是否竞选警长（优化版：降低上警概率，避免所有人上警）
        
        Args:
            game_state: 游戏状态
        
        Returns:
            是否竞选警长
        """
        try:
            # 先检查已有多少候选人
            existing_candidates = len([e for e in game_state.game_history 
                                      if e.event_type == "sheriff_candidate" 
                                      and e.round_number == game_state.round_number])
            
            prompt = PromptBuilder.build_sheriff_candidacy_prompt(
                self.player, game_state, existing_candidates
            )
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=0.6)
            
            # 解析响应
            response_lower = response.lower()
            wants_candidacy = any(keyword in response_lower 
                                 for keyword in ["是", "竞选", "yes", "参加", "愿意"])
            
            # 如果已经有5人以上上警，降低上警意愿（70%概率退却）
            import random
            if existing_candidates >= 5 and wants_candidacy:
                if random.random() < 0.7:  # 70%概率退却
                    wants_candidacy = False
            
            # 不同角色有不同倾向
            role_name = self.player.role.name
            if role_name == "预言家":
                # 预言家更倾向于上警（即使已经有3人，也有40%概率上）
                if not wants_candidacy and existing_candidates < 3:
                    wants_candidacy = random.random() < 0.4
            elif role_name == "村民":
                # 村民更谨慎，如果已经有很多人上警就不上了
                if wants_candidacy and existing_candidates >= 4:
                    wants_candidacy = False
            
            return wants_candidacy
            
        except Exception as e:
            logger.error(f"Player {self.player.player_id} 决定是否竞选失败: {str(e)}")
            # Fallback: 基于已有候选人数决定
            import random
            existing_candidates = len([e for e in game_state.game_history 
                                      if e.event_type == "sheriff_candidate" 
                                      and e.round_number == game_state.round_number])
            # 如果已经有5人以上，不上警
            if existing_candidates >= 5:
                return False
            # 否则25%概率上警（降低默认概率）
            return random.random() < 0.25
    
    async def vote_for_sheriff(self, game_state: GameState, candidates: List[int]) -> Optional[int]:
        """
        投票选警长
        
        Args:
            game_state: 游戏状态
            candidates: 候选人列表
        
        Returns:
            投票目标玩家ID
        """
        try:
            prompt = PromptBuilder.build_sheriff_vote_prompt(self.player, game_state, candidates)
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=0.6)
            
            # 解析投票目标
            target_id = DecisionMaker.parse_vote(response, game_state)
            if target_id and target_id in candidates:
                return target_id
            
            # 如果解析失败，随机选择一个候选人
            import random
            return random.choice(candidates) if candidates else None
        except Exception as e:
            logger.error(f"Player {self.player.player_id} 投票选警长失败: {str(e)}")
            import random
            return random.choice(candidates) if candidates else None
    
    async def make_witch_action(self, game_state: GameState,
                               attacked_target_id: Optional[int],
                               has_antidote: bool, has_poison: bool) -> Optional[Dict[str, Any]]:
        """
        女巫行动决策（救人/毒人）
        
        Args:
            game_state: 游戏状态
            attacked_target_id: 被攻击的目标ID
            has_antidote: 是否还有解药
            has_poison: 是否还有毒药
        
        Returns:
            行动决策 {"action_type": "save"/"poison"/"none", "target_id": ...}
        """
        try:
            prompt = PromptBuilder.build_witch_action_prompt(
                self.player, game_state, attacked_target_id, 
                has_antidote, has_poison
            )
            
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=0.6)
            
            # 解析响应
            decision = DecisionMaker.parse_json_response(response)
            if decision:
                action_type = decision.get("action_type", "none")
                if action_type in ["save", "poison", "none"]:
                    return {
                        "action_type": action_type,
                        "target_id": decision.get("target_id") if action_type != "none" else None
                    }
            
            # Fallback: 如果有解药且有被攻击目标，默认救人
            if has_antidote and attacked_target_id:
                return {"action_type": "save", "target_id": attacked_target_id}
            
            return {"action_type": "none", "target_id": None}
        
        except Exception as e:
            logger.error(f"Player {self.player.player_id} 女巫行动失败: {str(e)}")
            # Fallback
            if has_antidote and attacked_target_id:
                return {"action_type": "save", "target_id": attacked_target_id}
            return {"action_type": "none", "target_id": None}
    
    async def make_hunter_shot(self, game_state: GameState) -> Optional[int]:
        """
        猎人开枪决策
        
        Args:
            game_state: 游戏状态
        
        Returns:
            开枪目标玩家ID，如果无法开枪返回None
        """
        # 如果被女巫毒死，不能开枪
        if self.player.was_poisoned:
            logger.info(f"Player {self.player.player_id} 被女巫毒死，无法开枪")
            return None
        
        try:
            prompt = PromptBuilder.build_hunter_shot_prompt(self.player, game_state)
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=0.6)
            
            decision = DecisionMaker.parse_json_response(response)
            if decision:
                target_id = decision.get("target_id")
                if target_id:
                    # 验证目标是否有效
                    if any(p.player_id == target_id and p.alive 
                          for p in game_state.alive_players):
                        return target_id
            
            # Fallback: 随机选择一个
            alive_targets = [p for p in game_state.alive_players]
            if alive_targets:
                import random
                return random.choice(alive_targets).player_id
            
            return None
        
        except Exception as e:
            logger.error(f"Player {self.player.player_id} 猎人开枪失败: {str(e)}")
            # Fallback
            alive_targets = [p for p in game_state.alive_players]
            if alive_targets:
                import random
                return random.choice(alive_targets).player_id
            return None
    
    async def generate_sheriff_campaign_speech(self, game_state: GameState, 
                                             candidates: List[int]) -> str:
        """
        生成警上竞选发言
        
        Args:
            game_state: 游戏状态
            candidates: 候选人列表
        
        Returns:
            竞选发言内容
        """
        try:
            prompt = PromptBuilder.build_sheriff_campaign_speech_prompt(
                self.player, game_state, candidates
            )
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=0.7)
            
            speech = response.strip()
            # 不在生成时截断发言，完整保存（AI应自主控制发言长度在500字以内）
            # 移除前缀
            for prefix in ["我认为", "我的发言是", "我想说", "：", ":"]:
                if speech.startswith(prefix):
                    speech = speech[len(prefix):].strip()
            
            return speech if speech else "我想竞选警长，希望能带领大家找出狼人。"
        except Exception as e:
            logger.error(f"Player {self.player.player_id} 生成警上发言失败: {str(e)}")
            return "我想竞选警长，希望能带领大家找出狼人。"
    
    async def decide_sheriff_withdraw(self, game_state: GameState, 
                                     candidates: List[int]) -> bool:
        """
        决定是否退水（退出警长竞选）
        
        Args:
            game_state: 游戏状态
            candidates: 候选人列表
        
        Returns:
            是否退水
        """
        try:
            prompt = PromptBuilder.build_sheriff_withdraw_prompt(
                self.player, game_state, candidates
            )
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=0.6)
            
            # 解析响应（判断是否包含"退水"、"退出"等关键词）
            response_lower = response.lower()
            if any(keyword in response_lower for keyword in ["退水", "退出", "放弃", "withdraw", "退出竞选"]):
                return True
            return False
        except Exception as e:
            logger.error(f"Player {self.player.player_id} 决定是否退水失败: {str(e)}")
            # Fallback: 如果候选人多，30%概率退水
            import random
            return len(candidates) > 1 and random.random() < 0.3


