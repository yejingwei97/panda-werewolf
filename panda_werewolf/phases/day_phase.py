"""
白天阶段处理
"""
from typing import List, Dict, Any
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState, GameEvent
from panda_werewolf.ai.ai_player import AIPlayer
from panda_common.logger_config import logger


def format_player_id(player_id: int) -> str:
    """格式化玩家ID为显示名称"""
    return f"{player_id}号玩家"


class DayPhase:
    """白天阶段"""
    
    def __init__(self, game_state: GameState, ai_players: Dict[int, AIPlayer]):
        self.game_state = game_state
        self.ai_players = ai_players
    
    async def execute(self, night_results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        执行白天阶段
        
        Args:
            night_results: 夜晚行动结果
        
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
        
        # 公布死亡信息（完善版：区分平安夜被救和空刀）
        deaths = []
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
        
        # 确定发言顺序
        # 规则：
        # 1. 如果有死者，从死者的下一位开始（优先于警长决定）
        # 2. 如果没有死者且有警长，警长决定从自己的左边或右边开始（不能从自己开始）
        # 3. 如果没有死者也没有警长，从Player 1开始
        # 注意：白痴被投票后失去发言权，但仍存活，需要过滤
        # 确保按玩家ID排序，保证发言顺序的一致性
        alive_players = sorted(
            [p for p in self.game_state.alive_players 
             if not (p.role.name == "白痴" and p.idiot_revealed)],
            key=lambda p: p.player_id
        )
        if not alive_players:
            return []
        
        # 检查是否有警长且警长存活
        sheriff = None
        speech_order_reason = ""
        if self.game_state.sheriff_id:
            sheriff = next((p for p in alive_players if p.player_id == self.game_state.sheriff_id), None)
        
        # 如果有死者，从第一个死者的下一位开始（优先于警长决定）
        start_index = 0
        first_speaker_id = None
        if deaths:
            # 从死亡信息中提取第一个死亡的玩家ID
            first_dead_id = None
            # deaths现在是字符串列表，格式如 "Player X（被狼人攻击）"
            import re
            for death_info in deaths:
                match = re.search(r'Player (\d+)', death_info)
                if match:
                    first_dead_id = int(match.group(1))
                    break
            
            if first_dead_id:
                for i, p in enumerate(self.game_state.players):
                    if p.player_id == first_dead_id:
                        # 找到下一个存活的玩家
                        for j in range(i + 1, len(self.game_state.players)):
                            if self.game_state.players[j].alive:
                                for k, alive_p in enumerate(alive_players):
                                    if alive_p.player_id == self.game_state.players[j].player_id:
                                        start_index = k
                                        first_speaker_id = alive_p.player_id
                                        break
                                if start_index > 0:
                                    break
                        break
            
            if sheriff and first_speaker_id:
                speech_order_reason = f"警长 {format_player_id(sheriff.player_id)} 决定从死者下一位 {format_player_id(first_speaker_id)} 开始发言"
            elif first_speaker_id:
                speech_order_reason = f"从死者下一位 {format_player_id(first_speaker_id)} 开始发言"
        elif sheriff:
            # 无人死亡且有警长，警长决定从自己的左边或右边开始（不能从自己开始）
            # 找到警长在alive_players中的位置
            sheriff_index = None
            for i, p in enumerate(alive_players):
                if p.player_id == sheriff.player_id:
                    sheriff_index = i
                    break
            
            if sheriff_index is not None:
                # 从警长的右边（下一位）开始，让警长最后发言归票
                # 如果警长是最后一个，则从第一个开始
                if sheriff_index < len(alive_players) - 1:
                    start_index = sheriff_index + 1
                    first_speaker_id = alive_players[start_index].player_id
                else:
                    start_index = 0
                    first_speaker_id = alive_players[0].player_id
                
                direction = "右边" if sheriff_index < len(alive_players) - 1 else "开始"
                speech_order_reason = f"警长 {format_player_id(sheriff.player_id)} 决定从自己的{direction} {format_player_id(first_speaker_id)} 开始发言"
        else:
            # 无人死亡且无警长，从第一个存活玩家开始
            if alive_players:
                first_speaker_id = alive_players[0].player_id
                speech_order_reason = f"从 {format_player_id(first_speaker_id)} 开始发言"
        
        # 发言顺序
        speech_order = list(range(start_index, len(alive_players))) + list(range(0, start_index))
        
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
            
            logger.info(f"{format_player_id(player.player_id)} ({player.name}) 正在发言...")
            # 传递当前轮次已收集的发言，让当前玩家只能看到前置位发言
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
        
        return speeches

