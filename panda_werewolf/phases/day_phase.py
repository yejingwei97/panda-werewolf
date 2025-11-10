"""
白天阶段处理
"""
from typing import List, Dict, Any, Optional
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState, GameEvent
from panda_werewolf.core.message_bus import MessageBus, Subscriber, BeforePositionRule, create_default_subscription
from panda_werewolf.ai.ai_player import AIPlayer
from panda_werewolf.ai.prompts import PromptBuilder
from panda_common.logger_config import logger


def format_player_id(player_id: int) -> str:
    """格式化玩家ID为显示名称"""
    return f"{player_id}号玩家"


class DayPhase:
    """白天阶段"""
    
    def __init__(self, game_state: GameState, ai_players: Dict[int, AIPlayer], 
                 info_manager=None, message_bus: Optional[MessageBus] = None,
                 player_subscribers: Optional[Dict[int, Subscriber]] = None):
        """
        初始化白天阶段
        
        Args:
            game_state: 游戏状态
            ai_players: AI玩家字典
            info_manager: 信息管理器（可选）
            message_bus: 消息总线（可选）
            player_subscribers: 玩家订阅者字典（可选）
        """
        self.game_state = game_state
        self.ai_players = ai_players
        self.info_manager = info_manager
        self.message_bus = message_bus
        self.player_subscribers = player_subscribers or {}
    
    async def execute(self, night_results: Dict[str, Any], is_first_day: bool = False) -> List[Dict[str, Any]]:
        """
        执行白天阶段
        
        Args:
            night_results: 夜晚行动结果
            is_first_day: 是否是第一天（控制死讯公布和遗言的顺序）
        
        Returns:
            发言记录列表
        """
        logger.info(f"========== 第 {self.game_state.round_number} 轮 - 白天阶段 ==========")
        
        self.game_state.phase = "day"
        
        # 记录当前轮次的存活玩家信息（用于复盘）
        alive_player_ids = [p.player_id for p in self.game_state.alive_players]
        dead_player_ids = [p.player_id for p in self.game_state.dead_players]
        alive_info_event = GameEvent(
            event_type="alive_info",
            round_number=self.game_state.round_number,
            phase="day",
            player_id=None,
            content={
                "alive_players": alive_player_ids,
                "dead_players": dead_player_ids
            }
        )
        self.game_state.add_event(alive_info_event)
        
        # 初始化deaths列表（用于后续判断发言顺序）
        deaths = []
        
        # 公布死亡信息（完善版：区分平安夜被救和空刀）
        # 第一天：死讯在警长竞选后、遗言前公布（在game_engine中单独处理）
        # 后续天：死讯在day_phase开始时公布（这里处理）
        if not is_first_day:
            attacks = night_results.get("attacks", [])
            saves = night_results.get("saves", [])
            saved_ids = {s["target_id"] for s in saves}
            poisons = night_results.get("poisons", [])
            
            # 收集所有死亡（攻击但没被救、被毒死）
            for attack in attacks:
                if attack["target_id"] not in saved_ids:  # 没被救
                    deaths.append(f"{format_player_id(attack['target_id'])}（被狼人攻击）")
            
            for poison in poisons:
                deaths.append(f"{format_player_id(poison['target_id'])}（被女巫毒死）")
            
            # 构建详细的死亡播报信息
            # 规则：如果是平安夜（有人被救），不透露被攻击的玩家ID（只有女巫知道）
            announcement_lines = []
            if attacks:
                for attack in attacks:
                    target_id = attack["target_id"]
                    if target_id in saved_ids:
                        # 被攻击但被救 - 平安夜，不透露被攻击的玩家ID
                        # 所有玩家只知道"昨晚是平安夜"（可能是女巫救人，也可能是空刀）
                        pass  # 不添加任何信息，稍后统一处理
                    else:
                        # 被攻击且死亡 - 可以透露死亡信息
                        announcement_lines.append(f"- {format_player_id(target_id)}被狼人攻击，死亡。")
            else:
                # 空刀 - 在平安夜情况下也不透露，统一显示"平安夜"
                pass
            
            # 检查是否有被毒的
            if poisons:
                for poison in poisons:
                    announcement_lines.append(f"- {format_player_id(poison['target_id'])}被女巫使用毒药毒死。")
            
            # 生成最终播报信息（统一格式）
            # 统计死亡人数
            deaths_count = len(deaths)
            if announcement_lines or deaths_count > 0:
                # 有死亡的情况
                announcement_text = "[上帝播报] 昨晚发生以下情况：\n"
                if announcement_lines:
                    announcement_text += "\n".join(announcement_lines)
                announcement_text += f"\n\n共 {deaths_count} 人死亡。"
            else:
                # 平安夜（无人死亡）
                announcement_text = "[上帝播报] 昨晚是平安夜。"
            
            logger.info(announcement_text)
            death_event = GameEvent(
                event_type="death_announcement",
                round_number=self.game_state.round_number,
                phase="day",
                player_id=None,
                content=announcement_text
            )
            self.game_state.add_event(death_event)
            
            # 后续轮次：检查夜间死亡玩家中是否有猎人（被刀死亡的猎人可开枪）
            # 规范：开枪技能在公布死讯后立即发动
            # 需要通过info_manager回调到game_engine处理，这里只是标记
            # 实际开枪逻辑应该在game_engine中处理
            # 这里先记录需要开枪的猎人，返回给game_engine处理
            self.game_state.night_hunters_to_shoot = []
            for attack in attacks:
                target_id = attack["target_id"]
                if target_id not in saved_ids:  # 被刀且未被救
                    from panda_werewolf.models.player import Player
                    # 需要访问game_state的完整players列表
                    for player in self.game_state.players:
                        if player.player_id == target_id and not player.alive and player.role.name == "猎人":
                            if not player.was_poisoned and not player.hunter_shot_used:
                                self.game_state.night_hunters_to_shoot.append(player.player_id)
        else:
            # 第一天：死讯已在game_engine中公布，但这里需要构建deaths列表用于确定发言顺序
            attacks = night_results.get("attacks", [])
            saves = night_results.get("saves", [])
            saved_ids = {s["target_id"] for s in saves}
            poisons = night_results.get("poisons", [])
            
            # 收集所有死亡（攻击但没被救、被毒死）
            for attack in attacks:
                if attack["target_id"] not in saved_ids:  # 没被救
                    deaths.append(f"{format_player_id(attack['target_id'])}（被狼人攻击）")
            
            for poison in poisons:
                deaths.append(f"{format_player_id(poison['target_id'])}（被女巫毒死）")
        
        # 确定发言顺序
        # 规则：
        # 1. 如果有警长且警长存活，警长必须最后一个发言（无论是否有死者）
        # 2. 如果有死者，从死者的下一位开始（但不能是警长）
        # 3. 如果没有死者且有警长，警长决定从自己的左边或右边开始（不能从自己开始）
        # 4. 如果没有死者也没有警长，从Player 1开始
        # 注意：白痴被投票后保留发言权，只失去投票权
        # 确保按玩家ID排序，保证发言顺序的一致性
        alive_players = sorted(
            self.game_state.alive_players,
            key=lambda p: p.player_id
        )
        if not alive_players:
            return []
        
        # 检查是否有警长且警长存活
        sheriff = None
        sheriff_index = None
        speech_order_reason = ""
        if self.game_state.sheriff_id:
            sheriff = next((p for p in alive_players if p.player_id == self.game_state.sheriff_id), None)
            if sheriff:
                for i, p in enumerate(alive_players):
                    if p.player_id == sheriff.player_id:
                        sheriff_index = i
                        break
        
        # 确定第一个发言者
        start_index = 0
        first_speaker_id = None
        direction = "clockwise"  # 默认顺时针
        
        if deaths:
            # 如果有死者，从第一个死者的下一位开始（但不能是警长）
            first_dead_id = None
            # deaths现在是字符串列表，格式如 "X号玩家（被狼人攻击）"
            import re
            for death_info in deaths:
                match = re.search(r'(\d+)号玩家', death_info)
                if match:
                    first_dead_id = int(match.group(1))
                    break
            
            if first_dead_id:
                for i, p in enumerate(self.game_state.players):
                    if p.player_id == first_dead_id:
                        # 找到下一个存活的玩家（但不能是警长，因为警长要最后发言）
                        for j in range(i + 1, len(self.game_state.players)):
                            if self.game_state.players[j].alive:
                                next_player_id = self.game_state.players[j].player_id
                                # 如果下一个玩家是警长，跳过继续往后找
                                if sheriff and next_player_id == sheriff.player_id:
                                    continue
                                # 找到在alive_players中的位置
                                for k, alive_p in enumerate(alive_players):
                                    if alive_p.player_id == next_player_id:
                                        start_index = k
                                        first_speaker_id = alive_p.player_id
                                        break
                                if first_speaker_id:
                                    break
                        # 如果从死者后面开始循环，没找到非警长玩家，则从第一个开始找
                        if not first_speaker_id:
                            for j in range(0, len(self.game_state.players)):
                                if self.game_state.players[j].alive:
                                    next_player_id = self.game_state.players[j].player_id
                                    # 跳过警长
                                    if sheriff and next_player_id == sheriff.player_id:
                                        continue
                                    # 找到在alive_players中的位置
                                    for k, alive_p in enumerate(alive_players):
                                        if alive_p.player_id == next_player_id:
                                            start_index = k
                                            first_speaker_id = alive_p.player_id
                                            break
                                    if first_speaker_id:
                                        break
                        break
        
            # 如果没有找到合适的第一个发言者（可能所有死者后面都是警长），则从第一个非警长玩家开始
            if not first_speaker_id:
                if sheriff_index is not None:
                    # 从第一个非警长玩家开始
                    if sheriff_index == 0:
                        start_index = 1
                    else:
                        start_index = 0
                    first_speaker_id = alive_players[start_index].player_id
                else:
                    start_index = 0
                    first_speaker_id = alive_players[0].player_id
            
            # 如果有警长，也让警长决定方向（但起始位置是死者下一位）
            if sheriff:
                ai_sheriff = self.ai_players[sheriff.player_id]
                order_decision = await ai_sheriff.decide_speech_order(
                    self.game_state, alive_players, deaths
                )
                direction = order_decision.get("direction", "clockwise")
                direction_text = "顺时针" if direction == "clockwise" else "逆时针"
                reason = order_decision.get("reason", "")
                
                speech_order_reason = f"从死者下一位 {format_player_id(first_speaker_id)} 开始，{direction_text}发言，警长 {format_player_id(sheriff.player_id)} 最后发言归票"
                if reason:
                    speech_order_reason += f"（警长决定：{reason}）"
            elif first_speaker_id:
                speech_order_reason = f"从死者下一位 {format_player_id(first_speaker_id)} 开始发言"
        elif sheriff:
            # 无人死亡且有警长，让警长决定发言顺序（警左/警右，顺时针/逆时针）
            ai_sheriff = self.ai_players[sheriff.player_id]
            order_decision = await ai_sheriff.decide_speech_order(
                self.game_state, alive_players, deaths
            )
            
            start_from = order_decision.get("start_from", "right")
            direction = order_decision.get("direction", "clockwise")
            reason = order_decision.get("reason", "")
            
            # 确定起始玩家（警左或警右）
            if start_from == "left":
                # 从警左（前一个）开始
                if sheriff_index > 0:
                    start_index = sheriff_index - 1
                else:
                    start_index = len(alive_players) - 1  # 循环到最后一个
                first_speaker_id = alive_players[start_index].player_id
                start_from_text = "警左"
            else:
                # 从警右（后一个）开始
                if sheriff_index < len(alive_players) - 1:
                    start_index = sheriff_index + 1
                else:
                    start_index = 0
                first_speaker_id = alive_players[start_index].player_id
                start_from_text = "警右"
            
            direction_text = "顺时针" if direction == "clockwise" else "逆时针"
            speech_order_reason = f"警长 {format_player_id(sheriff.player_id)} 决定从{start_from_text} {format_player_id(first_speaker_id)} 开始，{direction_text}发言，警长最后发言归票"
            if reason:
                speech_order_reason += f"（理由：{reason}）"
        else:
            # 无人死亡且无警长，从第一个存活玩家开始
            if alive_players:
                first_speaker_id = alive_players[0].player_id
                speech_order_reason = f"从 {format_player_id(first_speaker_id)} 开始发言"
        
        # 构建发言顺序：根据警长的决定（警左/警右，顺时针/逆时针），确保警长在最后
        # direction 已经在上面根据是否有警长和是否有死者的情况设置了
        
        if sheriff_index is not None:
            # 如果有警长，确保警长在最后
            # 根据方向（顺时针/逆时针）和起始位置构建发言顺序
            speech_order = []
            n = len(alive_players)
            
            if direction == "clockwise":
                # 顺时针：按编号从小到大（玩家ID从小到大）
                # 从 start_index 开始，按顺序遍历，跳过警长，最后是警长
                current = start_index
                visited = set()
                
                # 遍历所有非警长玩家
                while len(visited) < n - 1:
                    if current != sheriff_index:
                        speech_order.append(current)
                        visited.add(current)
                    current = (current + 1) % n
                
                # 最后是警长
                speech_order.append(sheriff_index)
            else:
                # 逆时针：按编号从大到小（玩家ID从大到小）
                # 从 start_index 开始，逆序遍历，跳过警长，最后是警长
                current = start_index
                visited = set()
                
                # 遍历所有非警长玩家
                while len(visited) < n - 1:
                    if current != sheriff_index:
                        speech_order.append(current)
                        visited.add(current)
                    current = (current - 1) % n
                
                # 最后是警长
                speech_order.append(sheriff_index)
        else:
            # 没有警长，根据方向正常循环顺序
            if direction == "clockwise":
                speech_order = list(range(start_index, len(alive_players))) + list(range(0, start_index))
            else:
                # 逆时针
                speech_order = list(range(start_index, -1, -1)) + list(range(len(alive_players) - 1, start_index, -1))
        
        # 记录发言顺序信息到游戏历史（供复盘使用）
        if speech_order_reason and first_speaker_id is not None:
            speech_order_event = GameEvent(
                event_type="speech_order",
                round_number=self.game_state.round_number,
                phase="day",
                player_id=sheriff.player_id if sheriff else None,
                content={
                    "reason": speech_order_reason,
                    "first_speaker_id": first_speaker_id,
                    "speech_order": [alive_players[idx].player_id for idx in speech_order]
                }
            )
            self.game_state.add_event(speech_order_event)
            logger.info(f"发言顺序：{speech_order_reason}")
        
        # 收集发言（逐步收集，以便后续玩家能看到前置位发言）
        speeches = []
        for order, idx in enumerate(speech_order):
            player = alive_players[idx]
            ai_player = self.ai_players[player.player_id]
            
            # 动态更新订阅规则：添加前置位规则
            if self.message_bus and player.player_id in self.player_subscribers:
                subscriber = self.player_subscribers[player.player_id]
                # 添加前置位规则到订阅规则列表
                before_position_rule = BeforePositionRule(order + 1, alive_players)
                if before_position_rule not in subscriber.rules:
                    subscriber.rules.append(before_position_rule)
            
            logger.info(f"{format_player_id(player.player_id)} ({player.name}) 正在发言...")
            # 传递当前轮次已收集的发言，让当前玩家只能看到前置位发言
            # 打印第一个和第二个发言人员的prompt（仅用于排查问题）
            if order + 1 <= 2:
                prompt = PromptBuilder.build_speech_prompt(
                    player, self.game_state, order + 1, speeches
                )
                logger.info(f"\n{'='*80}\n[DEBUG] 第{self.game_state.round_number}轮 - 第{order + 1}个发言玩家 ({format_player_id(player.player_id)}) 的Prompt:\n{'='*80}\n{prompt}\n{'='*80}\n")
            speech = await ai_player.generate_speech(
                self.game_state, 
                order + 1, 
                current_round_speeches=speeches
            )
            
            # 记录发言
            player.add_speech(speech)
            event = GameEvent(
                event_type="speech",
                round_number=self.game_state.round_number,
                phase="day",
                player_id=player.player_id,
                content=speech
            )
            self.game_state.add_event(event)
            
            speeches.append({
                "player_id": player.player_id,
                "player_name": player.name,
                "speech": speech,
                "order": order + 1
            })
            
            logger.info(f"{format_player_id(player.player_id)}: \"{speech}\"")
            
            # 通过消息总线发布发言（包含发言顺序）
            if self.info_manager:
                self.info_manager.god_role.announce_speech(
                    player_id=player.player_id,
                    speech=speech,
                    round_number=self.game_state.round_number,
                    speech_order=order + 1
                )
                
                # 所有玩家拉取最新信息（消息总线会自动过滤前置位信息）
                from panda_werewolf.core.player_memory import PlayerMemory
                for ai_p in self.ai_players.values():
                    if hasattr(ai_p, 'player_memory') and isinstance(ai_p.player_memory, PlayerMemory):
                        ai_p.player_memory.pull_latest_info()
        
        return speeches

