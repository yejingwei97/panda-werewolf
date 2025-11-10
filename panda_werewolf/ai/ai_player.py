"""
AI玩家核心类
"""
from typing import Optional, List, Dict, Any, Tuple
import asyncio
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState
from panda_werewolf.services.llm_service import WerewolfLLMService
from panda_werewolf.ai.prompts import PromptBuilder, format_player_id
from panda_werewolf.ai.decision_maker import DecisionMaker
from panda_werewolf.config import get_config
from panda_common.logger_config import logger


class AIPlayer:
    """AI玩家 - 封装玩家和AI能力的结合"""
    
    def __init__(self, player: Player, memory):
        """
        初始化AI玩家
        
        Args:
            player: 玩家对象
            memory: PlayerMemory对象（必需）
        """
        self.player = player
        # 为每个玩家分配不同的API key
        self.llm_service = WerewolfLLMService(player_id=player.player_id)
        
        # 从配置加载 temperature 参数
        config = get_config()
        self.temp_speech = config.game.ai_temperature_speech
        self.temp_night_action = config.game.ai_temperature_night_action
        self.temp_voting = config.game.ai_temperature_voting
        self.temp_critical = config.game.ai_temperature_critical
        self.temp_general = config.game.ai_temperature_general
        
        # 使用新的记忆系统
        if memory is None:
            raise ValueError("memory 参数不能为 None，必须提供 PlayerMemory 对象")
        self.player_memory = memory
    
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
            response = await self.llm_service.generate_text(messages, temperature=self.temp_speech)
            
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
            response = await self.llm_service.generate_text(messages, temperature=self.temp_night_action)
            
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
                                      previous_discussions: List[Dict] = None,
                                      discussion_order: int = 1,
                                      total_werewolves: int = 1) -> Tuple[Optional[int], str]:
        """
        狼人参与团队讨论
        
        Args:
            game_state: 游戏状态
            discussion_round: 讨论轮次（固定为1，因为现在只有一轮讨论）
            previous_discussions: 前面狼人的讨论结果（后发言的狼人可以看到）
            discussion_order: 当前狼人的发言顺序（1表示第一个，2表示第二个，以此类推）
            total_werewolves: 狼人总数
            
        Returns:
            (目标玩家ID, 讨论发言内容)
        """
        try:
            prompt = PromptBuilder.build_night_action_prompt(
                self.player, game_state, "werewolf_discussion",
                discussion_round=discussion_round,
                previous_discussions=previous_discussions,
                discussion_order=discussion_order,
                total_werewolves=total_werewolves
            )
            
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=self.temp_speech)
            
            discussion = response.strip()
            
            # 从讨论中提取目标ID（如果提到的话）
            target_id = None
            import re
            
            # ⚠️ 重要：优先查找明确的建议模式，避免误提取讨论中提到的其他玩家号码
            
            # ⚠️ 修复：不再使用简单的关键词检查，因为"避免自刀"这样的否定表述会被误判
            # 改为：先检查是否有明确的"建议自刀"表述（不含数字），然后用正则表达式提取具体目标
            
            # 0. 先检查是否有明确的"建议自刀"表述（不带玩家编号）
            self_attack_direct_patterns = [
                r'(?:建议|我建议|提议|我提议).*?自刀',
                r'(?:建议|我建议|提议|我提议).*?[刀攻击].*?自己',
            ]
            negative_patterns = [
                r'(?:避免|不要|不能|禁止|别).*?自刀',
                r'(?:避免|不要|不能|禁止|别).*?[刀攻击].*?自己',
            ]
            
            has_self_attack_intent = any(re.search(p, discussion) for p in self_attack_direct_patterns)
            has_negative = any(re.search(p, discussion) for p in negative_patterns)
            
            if has_self_attack_intent and not has_negative:
                # 明确的自刀意图，且没有否定表述
                target_id = self.player.player_id
                logger.info(f"{self.player.get_display_name()} 在讨论中明确建议自刀（从关键词提取）")
            
            # 1. 如果不是自刀，查找明确的建议模式："建议刀X号"、"我建议刀X号"、"建议攻击X号"等
            if target_id is None:
                suggestion_patterns = [
                    r'(?:建议|我建议|提议|我提议).*?[刀攻击]\s*(\d+)[号]',
                    r'[刀攻击]\s*(\d+)[号玩家]',
                    r'[刀攻击]\s*(\d+)[号]\s*[玩家]',
                ]
                
                for pattern in suggestion_patterns:
                    match = re.search(pattern, discussion)
                    if match:
                        potential_id = int(match.group(1))
                        
                        # ⚠️ 修复：只有在明确的自刀上下文中，才认为是自刀
                        # 检查是否是自刀意图（排除"避免自刀"等否定表述）
                        if potential_id == self.player.player_id:
                            # 检查是否是明确的自刀建议（不是否定表述）
                            self_attack_patterns = [
                                rf'(?:建议|我建议|提议|我提议).*?[刀攻击].*?{self.player.player_id}[号]',
                                rf'[刀攻击].*?自己',
                                rf'自刀'
                            ]
                            # 检查否定表述
                            negative_patterns_detailed = [
                                rf'(?:避免|不要|不能|禁止|别).*?[自]?刀.*?{self.player.player_id}[号]?',
                                rf'(?:避免|不要|不能|禁止|别).*?自刀'
                            ]
                            
                            has_negative_detailed = any(re.search(p, discussion) for p in negative_patterns_detailed)
                            has_positive = any(re.search(p, discussion) for p in self_attack_patterns)
                            
                            if not has_negative_detailed and has_positive:
                                # 明确的自刀意图，且没有否定表述
                                target_id = self.player.player_id
                                logger.info(f"{self.player.get_display_name()} 在讨论中建议自刀（从建议模式提取）")
                                break
                            elif has_negative_detailed:
                                # 有否定表述（如"避免自刀"），跳过
                                logger.info(f"{self.player.get_display_name()} 讨论中提到自己但是否定表述（如'避免自刀'），跳过")
                                continue
                        
                        # 验证：必须是存活的好人
                        target = next((p for p in game_state.alive_players 
                                      if p.player_id == potential_id and 
                                      p.role.team.value == "good"), None)
                        if target:
                            target_id = potential_id
                            logger.info(f"{self.player.get_display_name()} 在讨论中建议攻击 {format_player_id(potential_id)}（从建议模式提取）")
                            break
            
            # 2. 如果上面的模式都没找到，尝试查找"X号玩家"模式（但要更谨慎）
            if target_id is None:
                # 查找所有"X号玩家"或"X号"的模式
                matches = re.findall(r'(\d+)[号玩家]|Player\s*(\d+)', discussion)
                if matches:
                    # 优先查找在"建议"、"刀"、"攻击"等关键词附近的数字
                    for match in matches:
                        potential_id = int(match[0] or match[1])
                        
                        # 检查这个数字是否在建议关键词附近（前后20个字符内）
                        pattern_near_keywords = rf'.{{0,20}}(?:建议|提议|刀|攻击).*?{potential_id}[号]|{potential_id}[号].*?.{{0,20}}(?:建议|提议|刀|攻击)'
                        if re.search(pattern_near_keywords, discussion):
                            # ⚠️ 修复：如果是自己，需要检查是否有否定表述
                            if potential_id == self.player.player_id:
                                # 检查否定表述
                                negative_patterns = [
                                    rf'(?:避免|不要|不能|禁止|别).*?[自]?刀.*?{self.player.player_id}[号]?',
                                    rf'(?:避免|不要|不能|禁止|别).*?自刀'
                                ]
                                has_negative = any(re.search(p, discussion) for p in negative_patterns)
                                
                                if not has_negative:
                                    target_id = self.player.player_id
                                    logger.info(f"{self.player.get_display_name()} 在讨论中建议自刀（从关键词附近提取）")
                                    break
                                else:
                                    # 有否定表述，跳过
                                    logger.info(f"{self.player.get_display_name()} 讨论中提到自己但有否定表述，跳过")
                                    continue
                            
                            # 验证：必须是存活的好人
                            target = next((p for p in game_state.alive_players 
                                          if p.player_id == potential_id and 
                                          p.role.team.value == "good"), None)
                            if target:
                                target_id = potential_id
                                logger.info(f"{self.player.get_display_name()} 在讨论中建议攻击 {format_player_id(potential_id)}（从关键词附近提取）")
                                break
                
                # 3. 如果还是没找到，尝试查找所有数字，但排除明显的非目标数字
                if target_id is None and matches:
                    for match in matches:
                        potential_id = int(match[0] or match[1])
                        
                        # 排除自己（除非明确说是自刀且没有否定表述）
                        if potential_id == self.player.player_id:
                            # 检查是否在讨论中明确提到要刀自己，且没有否定表述
                            positive_match = re.search(rf'(?:建议|提议).*?(?:刀|攻击).*?{self.player.player_id}[号]', discussion)
                            negative_patterns = [
                                rf'(?:避免|不要|不能|禁止|别).*?[自]?刀.*?{self.player.player_id}[号]?',
                                rf'(?:避免|不要|不能|禁止|别).*?自刀'
                            ]
                            has_negative = any(re.search(p, discussion) for p in negative_patterns)
                            
                            if positive_match and not has_negative:
                                target_id = self.player.player_id
                                logger.info(f"{self.player.get_display_name()} 在讨论中建议自刀（从所有数字中提取）")
                                break
                            continue  # 跳过自己，除非明确说是自刀
                        
                        # 验证：必须是存活的好人
                        target = next((p for p in game_state.alive_players 
                                      if p.player_id == potential_id and 
                                      p.role.team.value == "good"), None)
                        if target:
                            target_id = potential_id
                            logger.info(f"{self.player.get_display_name()} 在讨论中建议攻击 {format_player_id(potential_id)}（从所有数字中提取，可能存在误匹配）")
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
            # ⚠️ 重要：检查胜利条件！如果满足胜利条件，强制投票给好人目标，忽略讨论中的任何建议
            alive_werewolves = len([p for p in game_state.alive_players if p.role.team.value == "evil"])
            alive_good = len([p for p in game_state.alive_players if p.role.team.value == "good"])
            
            if alive_werewolves >= alive_good:
                # 胜利条件已满足！强制投票给好人目标
                good_targets = [p for p in game_state.alive_players 
                               if p.role.team.value == "good" and p.alive]
                if good_targets:
                    # 如果讨论中有共识的好人目标，优先使用共识目标
                    max_suggestions = max(discussion_suggestions.values()) if discussion_suggestions else 0
                    consensus_good_targets = [tid for tid, count in discussion_suggestions.items() 
                                            if count == max_suggestions and count >= 1
                                            and any(p.player_id == tid and p.role.team.value == "good" 
                                                   for p in game_state.alive_players)]
                    
                    if consensus_good_targets:
                        # 使用讨论共识中的好人目标
                        target_id = consensus_good_targets[0]
                        logger.info(f"{self.player.get_display_name()} 胜利条件已满足，使用讨论共识的好人目标：{format_player_id(target_id)}")
                        return target_id
                    else:
                        # 没有共识的好人目标，直接选择第一个好人目标
                        target_id = good_targets[0].player_id
                        logger.info(f"{self.player.get_display_name()} 胜利条件已满足，直接选择好人目标：{format_player_id(target_id)}")
                        return target_id
            
            # ⚠️ 重要：优先使用自己在讨论中建议的目标，确保投票与讨论一致
            my_suggestions = [d for d in discussion_history 
                            if d.get("werewolf_id") == self.player.player_id and d.get("target_id")]
            if my_suggestions:
                # 使用自己最近一次讨论中的建议
                latest_suggestion = my_suggestions[-1]
                my_discussion_target = latest_suggestion.get("target_id")
                my_opinion = latest_suggestion.get("opinion", "")
                
                if my_discussion_target:
                    # 允许自刀
                    if my_discussion_target == self.player.player_id:
                        # 自刀是允许的战术
                        logger.info(f"{self.player.get_display_name()} 最终投票选择自刀（基于讨论建议）")
                        return my_discussion_target
                    else:
                        target = next((p for p in game_state.alive_players 
                                     if p.player_id == my_discussion_target and p.alive and
                                     p.role.team.value == "good"), None)
                        if target:
                            # 先记录自己在讨论中的建议，用于验证最终投票的一致性
                            logger.info(f"{self.player.get_display_name()} 在讨论中建议攻击 {format_player_id(my_discussion_target)}，最终投票将基于此")
                            
                            # 基于讨论和共识，让AI做出最终投票（但应该与讨论建议一致）
                            prompt = PromptBuilder.build_werewolf_final_vote_prompt(
                                self.player, game_state, discussion_history, discussion_suggestions
                            )
                            messages = [{"role": "user", "content": prompt}]
                            response = await self.llm_service.generate_text(messages, temperature=self.temp_critical)
                            
                            ai_target_id = DecisionMaker.parse_night_action(response, game_state, "attack")
                            
                            # 验证：如果AI的投票与讨论建议不一致，强制使用讨论建议
                            if ai_target_id != my_discussion_target:
                                # 检查是否是合理的改变（比如跟随共识）
                                # 如果讨论中有明显共识（多数狼人建议另一个目标），允许跟随共识
                                max_suggestions = max(discussion_suggestions.values()) if discussion_suggestions else 0
                                consensus_targets = [tid for tid, count in discussion_suggestions.items() 
                                                    if count == max_suggestions and count >= 2]
                                
                                if ai_target_id in consensus_targets and ai_target_id != my_discussion_target:
                                    # 跟随共识，这是合理的
                                    logger.info(f"{self.player.get_display_name()} 最终投票跟随讨论共识，投票给 {format_player_id(ai_target_id)}（而非自己在讨论中建议的 {format_player_id(my_discussion_target)}）")
                                    target = next((p for p in game_state.alive_players 
                                                 if p.player_id == ai_target_id and p.alive and
                                                 p.role.team.value == "good"), None)
                                    if target:
                                        return ai_target_id
                                else:
                                    # 不一致且没有合理理由，强制使用讨论建议
                                    logger.warning(
                                        f"{self.player.get_display_name()} 最终投票与讨论建议不一致："
                                        f"讨论中建议 {format_player_id(my_discussion_target)}，但AI投票给 {format_player_id(ai_target_id) if ai_target_id else 'None'}，"
                                        f"强制修正为讨论建议的目标"
                                    )
                                    return my_discussion_target
                            else:
                                # 一致，使用AI的投票（即讨论建议）
                                return ai_target_id
            
            # 如果没有明确建议，基于讨论共识和AI决策
            prompt = PromptBuilder.build_werewolf_final_vote_prompt(
                self.player, game_state, discussion_history, discussion_suggestions
            )
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=self.temp_critical)
            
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
            response = await self.llm_service.generate_text(messages, temperature=self.temp_voting)
            
            target_id = DecisionMaker.parse_vote(response, game_state)
            
            # 如果玩家是警长，检查是否有归票，确保投票与归票一致
            if self.player.is_sheriff and game_state.sheriff_id == self.player.player_id:
                # 查找警长在本轮的发言，提取归票目标
                round_speeches = [event for event in game_state.game_history 
                                 if event.round_number == game_state.round_number 
                                 and event.event_type == "speech"]
                sheriff_nomination = None
                for event in round_speeches:
                    if event.player_id == self.player.player_id:
                        sheriff_speech = event.content
                        if sheriff_speech:
                            import re
                            # 匹配归票目标
                            patterns = [
                                r'归票\s*(\d+)号',
                                r'归票\s*(\d+)号玩家',
                                r'我归票\s*(\d+)号',
                                r'我归票\s*(\d+)号玩家',
                                r'今天出\s*(\d+)号',
                                r'今天出\s*(\d+)号玩家',
                                r'这轮出\s*(\d+)号',
                                r'这轮出\s*(\d+)号玩家',
                            ]
                            for pattern in patterns:
                                match = re.search(pattern, str(sheriff_speech))
                                if match:
                                    nominee_id = int(match.group(1))
                                    # 验证是否存活
                                    if any(p.player_id == nominee_id and p.alive 
                                          for p in game_state.alive_players):
                                        sheriff_nomination = nominee_id
                                        break
                            break
                
                # 如果警长有归票，强制投票与归票一致
                if sheriff_nomination:
                    if target_id != sheriff_nomination:
                        logger.warning(
                            f"警长 {self.player.get_display_name()} 在发言中归票 {format_player_id(sheriff_nomination)}，"
                            f"但投票时选择了 {format_player_id(target_id)}，强制修正为归票目标"
                        )
                        target_id = sheriff_nomination
            
            if target_id is None:
                # 如果解析失败，使用怀疑列表或随机选择
                suspicious_list = []
                # 使用新的记忆系统：从 suspicions 字典中获取怀疑列表
                # 按怀疑等级排序，优先选择怀疑等级高的
                suspicions = self.player_memory.memory.get("suspicions", {})
                if suspicions:
                    # 按怀疑等级降序排序
                    sorted_suspicions = sorted(
                        suspicions.items(),
                        key=lambda x: x[1].get("level", 0),
                        reverse=True
                    )
                    suspicious_list = [player_id for player_id, _ in sorted_suspicions]
                
                if suspicious_list:
                    # 从怀疑列表中选择
                    suspicious = [p for p in game_state.alive_players 
                                 if p.player_id in suspicious_list]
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
        决定是否竞选警长（基于策略和逻辑，而非随机）
        
        Args:
            game_state: 游戏状态
        
        Returns:
            是否竞选警长
        """
        try:
            # ⚠️ 重要：上警是同时决策的，玩家在决策时不知道其他玩家是否已经上警
            # 所以不传递 existing_candidates 给 prompt，避免违反游戏规则
            
            prompt = PromptBuilder.build_sheriff_candidacy_prompt(
                self.player, game_state, self.player_memory
            )
            messages = [{"role": "user", "content": prompt}]
            # 使用关键决策场景的 temperature，让AI更理性地做决策
            response = await self.llm_service.generate_text(messages, temperature=self.temp_critical)
            
            # 解析响应：更严格地解析"是"或"否"
            response_lower = response.lower().strip()
            
            # 检查明确表示"是"的关键词
            positive_keywords = ["是", "竞选", "yes", "参加", "愿意", "上警", "要"]
            # 检查明确表示"否"的关键词
            negative_keywords = ["否", "不", "no", "不竞选", "不上警", "不参加", "不愿意"]
            
            # 先检查是否有明确的否定
            has_negative = any(keyword in response_lower for keyword in negative_keywords)
            # 再检查是否有明确的肯定
            has_positive = any(keyword in response_lower for keyword in positive_keywords)
            
            # 如果同时有肯定和否定，以否定优先（更保守）
            if has_negative and has_positive:
                # 检查哪个更明确
                if "不" in response_lower[:20]:  # 前面的内容更重要
                    wants_candidacy = False
                else:
                    wants_candidacy = True
            elif has_negative:
                wants_candidacy = False
            elif has_positive:
                wants_candidacy = True
            else:
                # 如果无法解析，基于角色和已有候选人数做保守判断
                role_name = self.player.role.name
                if role_name == "预言家":
                    # 预言家通常应该上警（除非竞争过于激烈）
                    wants_candidacy = existing_candidates < 6
                elif existing_candidates >= 5:
                    # 如果已经有5人以上，默认不上警
                    wants_candidacy = False
                else:
                    # 其他情况默认不上警（保守策略）
                    wants_candidacy = False
                    logger.warning(f"无法解析玩家 {self.player.get_display_name()} 的上警决策，默认不上警。响应：{response}")
            
            # 对于预言家，如果AI决定不上警但竞争不激烈，记录警告（但尊重AI决策）
            role_name = self.player.role.name
            if role_name == "预言家" and not wants_candidacy and existing_candidates < 3:
                logger.info(f"预言家 {self.player.get_display_name()} 决定不上警（已有{existing_candidates}人上警），可能是战术选择")
            
            # 对于村民，如果已经有4人以上上警且AI决定上警，记录信息
            if role_name == "村民" and wants_candidacy and existing_candidates >= 4:
                logger.info(f"村民 {self.player.get_display_name()} 决定上警（已有{existing_candidates}人上警），可能是战术需要")
            
            return wants_candidacy
            
        except Exception as e:
            logger.error(f"Player {self.player.get_display_name()} 决定是否竞选失败: {str(e)}")
            # Fallback: 基于角色和已有候选人数做保守判断（不再使用随机）
            existing_candidates = len([e for e in game_state.game_history 
                                      if e.event_type == "sheriff_candidate" 
                                      and e.round_number == game_state.round_number])
            
            role_name = self.player.role.name
            # 预言家通常应该上警（除非竞争过于激烈）
            if role_name == "预言家":
                return existing_candidates < 6
            # 如果已经有5人以上，不上警
            elif existing_candidates >= 5:
                return False
            # 其他情况默认不上警（保守策略）
            else:
                return False
    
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
            response = await self.llm_service.generate_text(messages, temperature=self.temp_voting)
            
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
                               has_antidote: bool, has_poison: bool,
                               can_save_self: bool = True) -> Optional[Dict[str, Any]]:
        """
        女巫行动决策（救人/毒人）
        
        Args:
            game_state: 游戏状态
            attacked_target_id: 被攻击的目标ID
            has_antidote: 是否还有解药
            has_poison: 是否还有毒药
            can_save_self: 是否可以自救（首夜可以，之后不可）
        
        Returns:
            行动决策 {"action_type": "save"/"poison"/"none", "target_id": ...}
        """
        try:
            prompt = PromptBuilder.build_witch_action_prompt(
                self.player, game_state, attacked_target_id, 
                has_antidote, has_poison, can_save_self
            )
            
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=self.temp_voting)
            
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
            response = await self.llm_service.generate_text(messages, temperature=self.temp_voting)
            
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
                self.player, game_state, candidates, self.player_memory
            )
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=self.temp_general)
            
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
            response = await self.llm_service.generate_text(messages, temperature=self.temp_voting)
            
            # 解析响应（判断是否包含"退水"、"退出"等关键词）
            response_lower = response.lower()
            if any(keyword in response_lower for keyword in ["退水", "退出", "放弃", "withdraw", "退出竞选"]):
                return True
            return False
        except Exception as e:
            logger.error(f"Player {self.player.player_id} 决定是否退水失败: {str(e)}")
            # Fallback: 如果候选人多，30%概率退水
            import random
    
    async def decide_speech_order(self, game_state: GameState,
                                 alive_players: List[Player],
                                 deaths: List[str]) -> Dict[str, str]:
        """
        警长决定发言顺序（警左/警右，顺时针/逆时针）
        
        Args:
            game_state: 游戏状态
            alive_players: 存活玩家列表（已排序）
            deaths: 死亡玩家列表（字符串格式）
        
        Returns:
            包含 start_from ("left" 或 "right") 和 direction ("clockwise" 或 "counterclockwise") 的字典
        """
        try:
            from panda_werewolf.ai.decision_maker import DecisionMaker
            
            prompt = PromptBuilder.build_speech_order_decision_prompt(
                self.player, game_state, alive_players, deaths
            )
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=self.temp_general)
            
            # 解析响应
            decision = DecisionMaker.parse_speech_order_decision(response)
            logger.info(f"警长 {format_player_id(self.player.player_id)} 决定发言顺序：{decision}")
            return decision
        except Exception as e:
            logger.error(f"警长 {format_player_id(self.player.player_id)} 决定发言顺序失败: {str(e)}")
            # Fallback: 默认从右边开始，顺时针
            return {
                "start_from": "right",
                "direction": "clockwise",
                "reason": "默认设置（决策失败）"
            }

    async def make_wolf_king_shot(self, game_state: GameState) -> Optional[int]:
        """
        狼王开枪决策
        
        规则：
        - 被投票放逐或被猎人开枪时可开枪
        - 被女巫毒杀不能开枪
        - 自爆不能开枪
        
        Args:
            game_state: 游戏状态
        
        Returns:
            开枪目标玩家ID，如果无法开枪返回None
        """
        # 如果被女巫毒死或自爆，不能开枪
        if self.player.was_poisoned:
            logger.info(f"Player {self.player.player_id} (狼王) 被女巫毒死，无法开枪")
            return None
        
        if self.player.is_suicide:
            logger.info(f"Player {self.player.player_id} (狼王) 自爆，无法开枪")
            return None
        
        try:
            prompt = PromptBuilder.build_wolf_king_shot_prompt(self.player, game_state)
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_service.generate_text(messages, temperature=self.temp_voting)
            
            decision = DecisionMaker.parse_json_response(response)
            if decision:
                target_id = decision.get("target_id")
                if target_id:
                    # 验证目标是否有效
                    if any(p.player_id == target_id and p.alive 
                          for p in game_state.alive_players):
                        logger.info(f"狼王 {format_player_id(self.player.player_id)} 决定开枪射击 {format_player_id(target_id)}")
                        return target_id
            
            # Fallback: 随机选择一个好人
            good_players = [p for p in game_state.alive_players 
                           if p.role.team.value == "good"]
            if good_players:
                import random
                target = random.choice(good_players)
                logger.info(f"狼王 {format_player_id(self.player.player_id)} 随机选择开枪目标 {format_player_id(target.player_id)}")
                return target.player_id
            
            return None
        
        except Exception as e:
            logger.error(f"Player {self.player.player_id} (狼王) 开枪决策失败: {str(e)}")
            # Fallback: 随机选择一个好人
            good_players = [p for p in game_state.alive_players 
                           if p.role.team.value == "good"]
            if good_players:
                import random
                return random.choice(good_players).player_id
            return None


