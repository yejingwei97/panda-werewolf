"""
输出格式化工具
"""
from typing import List, Dict, Any
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState


def format_player_id(player_id: int) -> str:
    """格式化玩家ID为显示名称"""
    return f"{player_id}号玩家"


class GameFormatter:
    """游戏输出格式化器"""
    
    @staticmethod
    def format_round_header(game_state: GameState) -> str:
        """格式化轮次头部"""
        return f"\n{'='*60}\nRound {game_state.round_number}:\n{'='*60}"
    
    @staticmethod
    def format_players_info(game_state: GameState) -> str:
        """格式化玩家信息"""
        lines = [f"Players: {len(game_state.players)}"]
        for player in game_state.players:
            status = "Alive" if player.alive else "Dead"
            sheriff_marker = " [Sheriff]" if player.is_sheriff else ""
            lines.append(f"- {format_player_id(player.player_id)} ({player.name}) - {player.role.name} ({status}){sheriff_marker}")
        return "\n".join(lines)
    
    @staticmethod
    def format_night_results(night_results: Dict[str, Any]) -> str:
        """格式化夜晚结果"""
        if not any([night_results.get("attacks"), night_results.get("checks"), 
                   night_results.get("saves"), night_results.get("poisons")]):
            return "Night:\n- No actions."
        
        lines = ["Night:"]
        
        # 攻击信息
        for attack in night_results.get("attacks", []):
            lines.append(f"- Werewolf attacks {format_player_id(attack['target_id'])}.")
        
        # 救人信息
        for save in night_results.get("saves", []):
            lines.append(f"- Witch saves {format_player_id(save['target_id'])}.")
        
        # 毒人信息
        for poison in night_results.get("poisons", []):
            lines.append(f"- Witch poisons {format_player_id(poison['target_id'])}.")
        
        # 查验信息（不公开具体结果，只显示行动）
        for check in night_results.get("checks", []):
            lines.append(f"- Seer checks {format_player_id(check['target_id'])}.")
        
        return "\n".join(lines)
    
    @staticmethod
    def format_last_words(game_state: GameState) -> str:
        """格式化遗言"""
        last_words_events = [e for e in game_state.game_history 
                            if e.event_type == "last_words"]
        if not last_words_events:
            return ""
        
        lines = ["Last Words:"]
        for event in last_words_events:
            player = next((p for p in game_state.players if p.player_id == event.player_id), None)
            player_name = player.name if player else format_player_id(event.player_id)
            lines.append(f"- {format_player_id(event.player_id)} ({player_name}): \"{event.content}\"")
        
        return "\n".join(lines)
    
    @staticmethod
    def format_day_speeches(speeches: List[Dict[str, Any]]) -> str:
        """格式化白天发言"""
        if not speeches:
            return "Day:\n- No speeches."
        
        lines = ["Day:"]
        for speech_info in speeches:
            lines.append(f"- {format_player_id(speech_info['player_id'])} ({speech_info['player_name']}): \"{speech_info['speech']}\"")
        
        return "\n".join(lines)
    
    @staticmethod
    def format_voting_results(voting_result: Dict[str, Any]) -> str:
        """格式化投票结果"""
        if not voting_result:
            return "Voting Results:\n- No one was voted off."
        
        lines = ["Voting Results:"]
        
        # 显示每个玩家的得票数
        vote_counts = voting_result.get("vote_counts", {})
        for target_id, count in sorted(vote_counts.items(), key=lambda x: x[1], reverse=True):
            # 如果是小数（1.5票），显示为1.5票
            if isinstance(count, float) and count % 1 != 0:
                lines.append(f"- {format_player_id(target_id)}: {count} 票（含警长票）")
            else:
                lines.append(f"- {format_player_id(target_id)}: {int(count)} vote{'s' if count > 1 else ''}")
        
        eliminated_id = voting_result.get("eliminated_id")
        eliminated_name = voting_result.get("eliminated_name", "")
        idiot_revealed = voting_result.get("idiot_revealed")
        
        if idiot_revealed:
            # 白痴被投票但未死亡
            lines.append(f"- {format_player_id(idiot_revealed)} (白痴) 被投票淘汰，但发动技能不死，失去投票权和发言权")
        elif eliminated_id:
            lines.append(f"- {format_player_id(eliminated_id)} ({eliminated_name}) is voted off.")
            
            # 如果有猎人开枪
            hunter_shot = voting_result.get("hunter_shot")
            if hunter_shot:
                lines.append(f"- Hunter {format_player_id(eliminated_id)} shoots {format_player_id(hunter_shot)}.")
        
        return "\n".join(lines)
    
    @staticmethod
    def format_round_summary(game_state: GameState, night_results: Dict[str, Any],
                            speeches: List[Dict[str, Any]], voting_result: Dict[str, Any]) -> str:
        """格式化整轮摘要"""
        parts = [
            GameFormatter.format_round_header(game_state),
            GameFormatter.format_players_info(game_state),
            "",
            GameFormatter.format_night_results(night_results),
            "",
            GameFormatter.format_day_speeches(speeches),
            ""
        ]
        
        if voting_result:
            parts.append(GameFormatter.format_voting_results(voting_result))
        
        return "\n".join(parts)
    
    @staticmethod
    def format_game_result(game_state: GameState) -> str:
        """格式化游戏最终结果"""
        result = f"\n{'='*60}\n游戏结束\n{'='*60}\n"
        result += f"{game_state.game_result}\n\n"
        
        result += "最终存活玩家：\n"
        for player in game_state.alive_players:
            sheriff_marker = " [警长]" if player.is_sheriff else ""
            result += f"- {format_player_id(player.player_id)} ({player.name}) - {player.role.name}{sheriff_marker}\n"
        
        if game_state.sheriff_id:
            sheriff = next((p for p in game_state.players if p.player_id == game_state.sheriff_id), None)
            if sheriff:
                result += f"\n警长：{format_player_id(game_state.sheriff_id)} ({sheriff.name})\n"
        
        result += "\n游戏历史记录：\n"
        for i, event in enumerate(game_state.game_history, 1):
            result += f"{i}. [{event.phase}] {event.event_type}: {event.content}\n"
        
        return result

