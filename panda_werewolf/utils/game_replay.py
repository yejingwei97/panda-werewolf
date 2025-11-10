"""
游戏复盘保存工具
专门用于保存游戏相关信息，不包含调试日志
"""
import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple


def format_player_id(player_id: int) -> str:
    """格式化玩家ID为显示名称"""
    return f"{player_id}号玩家"

# 时区处理：优先使用 zoneinfo（Python 3.9+），否则使用 pytz
try:
    from zoneinfo import ZoneInfo
    TZ_AVAILABLE = True
except ImportError:
    try:
        from backports.zoneinfo import ZoneInfo
        TZ_AVAILABLE = True
    except ImportError:
        try:
            import pytz
            TZ_AVAILABLE = False
        except ImportError:
            # 如果都没有，使用 UTC
            TZ_AVAILABLE = False
            pytz = None

from panda_werewolf.core.game_state import GameState
from panda_werewolf.models.player import Player
from panda_common.logger_config import logger


class GameReplaySaver:
    """游戏复盘保存器 - 专门存放游戏复盘信息"""
    
    def __init__(self, output_dir: str = "replays"):
        """
        初始化复盘保存器
        
        Args:
            output_dir: 输出目录（专门用于存放复盘信息）
        """
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 复盘文件路径（在游戏开始时创建）
        self.json_filepath: Optional[str] = None
        self.txt_filepath: Optional[str] = None
        self.game_start_timestamp: Optional[str] = None
    
    @classmethod
    def get_utc8_timestamp(cls, format_str: str = "%Y%m%d_%H%M%S") -> str:
        """
        获取 UTC-8 时区的当前时间戳
        
        Args:
            format_str: 时间格式字符串
        
        Returns:
            格式化的时间戳字符串
        """
        if TZ_AVAILABLE:
            tz_beijing = ZoneInfo("Asia/Shanghai")
            now_utc8 = datetime.now(tz_beijing)
        elif pytz:
            tz_beijing = pytz.timezone("Asia/Shanghai")
            now_utc8 = datetime.now(tz_beijing)
        else:
            # 回退：使用本地时间（假设为 UTC-8）
            now_utc8 = datetime.now()
        return now_utc8.strftime(format_str)
    
    def initialize_replay(self, players: List[Player]) -> Tuple[str, str]:
        """
        初始化复盘文件（在游戏开始时调用）
        
        Args:
            players: 玩家列表
        
        Returns:
            (json_filepath, txt_filepath) 复盘文件路径
        """
        # 使用 UTC-8 时区获取游戏开始时间
        if TZ_AVAILABLE:
            tz_beijing = ZoneInfo("Asia/Shanghai")
            now_utc8 = datetime.now(tz_beijing)
        elif pytz:
            tz_beijing = pytz.timezone("Asia/Shanghai")
            now_utc8 = datetime.now(tz_beijing)
        else:
            now_utc8 = datetime.now()
        
        # 文件名格式：replay_日期_游戏开始时间_微秒_进程ID(utc-8)
        # 添加微秒级时间戳和进程ID，避免多个进程同时运行时文件名冲突
        date_str = now_utc8.strftime("%Y%m%d")
        time_str = now_utc8.strftime("%H%M%S")
        microsecond = now_utc8.microsecond
        process_id = os.getpid()
        self.game_start_timestamp = f"{date_str}_{time_str}_{microsecond:06d}_pid{process_id}"
        
        json_filename = f"replay_{date_str}_{time_str}_{microsecond:06d}_pid{process_id}(utc-8).json"
        txt_filename = f"replay_{date_str}_{time_str}_{microsecond:06d}_pid{process_id}(utc-8).txt"
        
        self.json_filepath = os.path.join(self.output_dir, json_filename)
        self.txt_filepath = os.path.join(self.output_dir, txt_filename)
        
        # 初始化JSON复盘文件（只包含基本信息）
        initial_data = {
            "game_info": {
                "total_players": len(players),
                "game_start_time": self.game_start_timestamp,
                "sheriff_id": None,
                "total_rounds": 0,
                "game_result": None
            },
            "players": [
                {
                    "player_id": player.player_id,
                    "name": player.name,
                    "role": player.role.name,
                    "team": player.role.team.value,
                    "is_sheriff": False,
                    "final_status": "alive",
                    "speeches_count": 0,
                    "votes_count": 0,
                    "night_actions_count": 0
                }
                for player in players
            ],
            "rounds": [],
            "game_history": []
        }
        
        with open(self.json_filepath, 'w', encoding='utf-8') as f:
            json.dump(initial_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"游戏复盘文件已创建: {self.json_filepath}")
        
        return self.json_filepath, self.txt_filepath
    
    def save_replay(self, game_state: GameState, players: List[Player], 
                   game_result: Dict[str, Any]) -> str:
        """
        保存游戏复盘（在游戏结束时调用）
        
        Args:
            game_state: 游戏状态
            players: 玩家列表
            game_result: 游戏结果
        
        Returns:
            保存的文件路径
        """
        # 如果游戏开始时已创建文件，则使用该文件；否则创建新文件
        if self.json_filepath and os.path.exists(self.json_filepath):
            filepath = self.json_filepath
            # 读取现有数据
            with open(filepath, 'r', encoding='utf-8') as f:
                replay_data = json.load(f)
        else:
            # 如果文件不存在，创建新文件（兼容旧代码）
            if TZ_AVAILABLE:
                tz_beijing = ZoneInfo("Asia/Shanghai")
                now_utc8 = datetime.now(tz_beijing)
            elif pytz:
                tz_beijing = pytz.timezone("Asia/Shanghai")
                now_utc8 = datetime.now(tz_beijing)
            else:
                now_utc8 = datetime.now()
            date_str = now_utc8.strftime("%Y%m%d")
            time_str = now_utc8.strftime("%H%M%S")
            microsecond = now_utc8.microsecond
            process_id = os.getpid()
            filename = f"replay_{date_str}_{time_str}_{microsecond:06d}_pid{process_id}(utc-8).json"
            filepath = os.path.join(self.output_dir, filename)
            replay_data = {
                "game_info": {
                    "total_players": len(players),
                    "total_rounds": game_state.round_number,
                    "game_result": game_state.game_result,
                    "sheriff_id": game_state.sheriff_id,
                    "timestamp": timestamp
                },
                "players": [],
                "rounds": [],
                "game_history": []
            }
        
        # 更新游戏信息
        replay_data["game_info"].update({
            "total_rounds": game_state.round_number,
            "game_result": game_state.game_result,
            "sheriff_id": game_state.sheriff_id,
            "game_end_time": self.get_utc8_timestamp()
        })
        
        # 清空并重建轮次和历史（因为游戏事件会在游戏过程中变化）
        replay_data["rounds"] = []
        replay_data["game_history"] = []
        
        # 更新玩家信息（包含真实身份）
        for i, player in enumerate(players):
            player_data = {
                "player_id": player.player_id,
                "name": player.name,
                "role": player.role.name,
                "team": player.role.team.value,
                "is_sheriff": player.is_sheriff,
                "final_status": "alive" if player.alive else "dead",
                "speeches_count": len(player.speeches),
                "votes_count": len(player.votes),
                "night_actions_count": len(player.night_actions)
            }
            # 如果已有玩家数据，更新；否则添加
            if i < len(replay_data["players"]):
                replay_data["players"][i].update(player_data)
            else:
                replay_data["players"].append(player_data)
        
        # 按轮次组织历史事件
        for round_num in range(1, game_state.round_number + 1):
            round_events = {
                "round": round_num,
                "phases": {
                    "night": [],
                    "day": [],
                    "voting": []
                }
            }
            
            for event in game_state.game_history:
                if event.round_number == round_num:
                    event_dict = {
                        "event_type": event.event_type,
                        "player_id": event.player_id,
                        "content": event.content,
                        "phase": event.phase
                    }
                    
                    if event.phase in round_events["phases"]:
                        round_events["phases"][event.phase].append(event_dict)
                    else:
                        # 特殊阶段（如警长竞选）
                        if "special" not in round_events["phases"]:
                            round_events["phases"]["special"] = []
                        round_events["phases"]["special"].append(event_dict)
            
            if round_events["phases"]["night"] or round_events["phases"]["day"] or \
               round_events["phases"]["voting"] or round_events["phases"].get("special"):
                replay_data["rounds"].append(round_events)
        
        # 保存完整的游戏历史（按时间顺序）
        for event in game_state.game_history:
            replay_data["game_history"].append({
                "round_number": event.round_number,
                "phase": event.phase,
                "event_type": event.event_type,
                "player_id": event.player_id,
                "content": event.content
            })
        
        # 保存信息流数据、玩家记忆和消息总线历史（如果提供）
        if "info_flow" in game_result:
            replay_data["info_flow"] = game_result["info_flow"]
        if "player_memories" in game_result:
            replay_data["player_memories"] = game_result["player_memories"]
        if "message_bus" in game_result:
            replay_data["message_bus"] = game_result["message_bus"]
        
        # 保存到文件
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(replay_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"游戏复盘已保存到: {filepath}")
        return filepath
    
    def save_replay_text(self, game_state: GameState, players: List[Player],
                        game_result: Dict[str, Any]) -> str:
        """
        保存游戏复盘（文本格式）（在游戏结束时调用）
        
        Args:
            game_state: 游戏状态
            players: 玩家列表
            game_result: 游戏结果
        
        Returns:
            保存的文件路径
        """
        # 如果游戏开始时已创建文件，则使用该文件；否则创建新文件
        if self.txt_filepath:
            filepath = self.txt_filepath
        else:
            # 如果文件不存在，创建新文件（兼容旧代码）
            if TZ_AVAILABLE:
                tz_beijing = ZoneInfo("Asia/Shanghai")
                now_utc8 = datetime.now(tz_beijing)
            elif pytz:
                tz_beijing = pytz.timezone("Asia/Shanghai")
                now_utc8 = datetime.now(tz_beijing)
            else:
                now_utc8 = datetime.now()
            date_str = now_utc8.strftime("%Y%m%d")
            time_str = now_utc8.strftime("%H%M%S")
            microsecond = now_utc8.microsecond
            process_id = os.getpid()
            filename = f"replay_{date_str}_{time_str}_{microsecond:06d}_pid{process_id}(utc-8).txt"
            filepath = os.path.join(self.output_dir, filename)
        
        timestamp = self.game_start_timestamp or self.get_utc8_timestamp()
        game_end_time = self.get_utc8_timestamp()
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("AI狼人杀游戏复盘\n")
            f.write("=" * 60 + "\n\n")
            
            # 游戏基本信息
            f.write("游戏信息：\n")
            f.write(f"  玩家总数：{len(players)}\n")
            f.write(f"  总轮次：{game_state.round_number}\n")
            f.write(f"  游戏结果：{game_state.game_result}\n")
            if game_state.sheriff_id:
                sheriff = next((p for p in players if p.player_id == game_state.sheriff_id), None)
                f.write(f"  警长：{format_player_id(game_state.sheriff_id)} ({sheriff.name if sheriff else 'Unknown'})\n")
            f.write(f"  游戏开始时间：{timestamp}\n")
            f.write(f"  游戏结束时间：{game_end_time}\n\n")
            
            # 玩家身份信息
            f.write("玩家身份（复盘可见）：\n")
            for player in players:
                status = "存活" if player.alive else "死亡"
                sheriff_marker = " [警长]" if player.is_sheriff else ""
                f.write(f"  {format_player_id(player.player_id)} ({player.name}): {player.role.name} ({player.role.team.value}) - {status}{sheriff_marker}\n")
            f.write("\n")
            
            # 按轮次输出
            for round_num in range(1, game_state.round_number + 1):
                f.write(f"\n{'='*60}\n")
                f.write(f"Round {round_num}\n")
                f.write(f"{'='*60}\n\n")
                
                # 夜晚阶段
                night_events = [e for e in game_state.game_history 
                              if e.round_number == round_num and e.phase == "night"]
                if night_events:
                    f.write("Night:\n")
                    
                    # 收集狼人协商和攻击事件，避免重复显示
                    discussion_events = [e for e in night_events 
                                        if e.event_type == "night_action" and
                                        isinstance(e.content, dict) and
                                        e.content.get("action_type") == "werewolf_discussion"]
                    attack_events = [e for e in night_events 
                                    if e.event_type == "night_action" and
                                    isinstance(e.content, dict) and
                                    e.content.get("action_type") == "attack"]
                    shown_attacks = set()  # 记录已显示的攻击，避免重复
                    
                    # 显示狼人协商和攻击过程
                    # 从当前轮次的讨论事件中获取讨论内容（而不是从全局night_actions）
                    discussion_records = []
                    werewolf_ids_for_display = []
                    
                    # 从讨论事件中获取狼人ID和讨论记录
                    if discussion_events:
                        for event in discussion_events:
                            if isinstance(event.content, dict):
                                temp_ids = event.content.get("werewolf_ids", [])
                                temp_discussions = event.content.get("discussions", [])
                                if temp_ids:
                                    werewolf_ids_for_display = temp_ids
                                    # 只使用当前轮次的讨论记录
                                    discussion_records = temp_discussions
                                    break
                    
                    if discussion_records and werewolf_ids_for_display:
                        f.write(f"  - 狼人团队讨论（参与狼人：{', '.join([format_player_id(w) for w in werewolf_ids_for_display])}）\n")
                        
                        # 显示讨论（现在只有一轮，按发言顺序显示）
                        if discussion_records:
                            for disc in discussion_records:
                                werewolf_id = disc.get("werewolf_id")
                                opinion = disc.get("opinion", "")
                                target_id = disc.get("target_id")
                                target_display = format_player_id(target_id) if target_id else "未确定"
                                f.write(f"    • {format_player_id(werewolf_id)}：{opinion}\n")
                                if target_id:
                                    f.write(f"      → 建议攻击：{target_display}\n")
                    
                    # 显示最终攻击决定
                    for event in discussion_events:
                        if isinstance(event.content, dict):
                            final_target = event.content.get("final_target_id")
                            if final_target:
                                shown_attacks.add(final_target)
                                f.write(f"    → 最终决定：狼人团队攻击 {format_player_id(final_target)}\n")
                                break  # 只需要显示一次
                    
                    # 显示其他夜晚事件
                    for event in night_events:
                        # 跳过死亡事件（后面统一显示）
                        if event.event_type == "death":
                            continue
                        elif event.event_type == "night_action":
                            if isinstance(event.content, dict):
                                action_type = event.content.get("action_type")
                                target_id = event.content.get("target_id")
                                
                                # 如果已经通过协商过程显示了攻击，跳过重复的攻击事件
                                if action_type == "attack" and target_id in shown_attacks:
                                    continue
                                
                                if action_type == "attack":
                                    attacker_id = event.player_id
                                    werewolf_ids = event.content.get("werewolf_ids", [])
                                    if werewolf_ids and len(werewolf_ids) > 1:
                                        f.write(f"  - 狼人团队（{', '.join([format_player_id(w) for w in werewolf_ids])}）攻击了 {format_player_id(target_id)}\n")
                                    else:
                                        f.write(f"  - 狼人 {format_player_id(attacker_id)} 攻击了 {format_player_id(target_id)}\n")
                                elif action_type == "check":
                                    result = event.content.get("result")
                                    f.write(f"  - 预言家查验 {format_player_id(target_id)}，结果：{result}\n")
                                elif action_type == "save":
                                    f.write(f"  - 女巫使用解药救了 {format_player_id(target_id)}\n")
                                elif action_type == "poison":
                                    f.write(f"  - 女巫使用毒药毒了 {format_player_id(target_id)}\n")
                    
                    # 显示夜晚的死亡和警徽转移
                    night_deaths = [e for e in night_events if e.event_type == "death"]
                    for event in night_deaths:
                        dead_player = next((p for p in players if p.player_id == event.player_id), None)
                        dead_role = dead_player.role.name if dead_player else "未知"
                        f.write(f"  - {format_player_id(event.player_id)} [{dead_role}] {event.content if isinstance(event.content, str) else ''}\n")
                    
                    # 显示夜晚阶段的警徽转移事件
                    badge_transfers = [e for e in night_events if e.event_type == "sheriff_badge_transferred"]
                    for event in badge_transfers:
                        if event.content:
                            f.write(f"  - [警徽转移] {event.content}\n")
                    badge_lost = [e for e in night_events if e.event_type == "sheriff_badge_lost"]
                    for event in badge_lost:
                        if event.content:
                            f.write(f"  - [警徽消失] {event.content}\n")
                    
                    f.write("\n")
                
                # 警长竞选阶段（第一轮）
                if round_num == 1:
                    sheriff_events = [e for e in game_state.game_history 
                                     if e.round_number == round_num and e.phase == "sheriff_election"]
                    if sheriff_events:
                        f.write("Sheriff Election:\n")
                        # 显示竞选环节
                        candidates = []
                        for event in sheriff_events:
                            if event.event_type == "sheriff_candidate":
                                candidates.append(event.player_id)
                                candidate = next((p for p in players if p.player_id == event.player_id), None)
                                candidate_name = candidate.name if candidate else format_player_id(event.player_id)
                                f.write(f"  - {format_player_id(event.player_id)} ({candidate_name}) 竞选警长\n")
                        
                        # 显示警上发言
                        for event in sheriff_events:
                            if event.event_type == "sheriff_speech":
                                speaker = next((p for p in players if p.player_id == event.player_id), None)
                                speaker_name = speaker.name if speaker else format_player_id(event.player_id)
                                speaker_role = speaker.role.name if speaker else "未知"
                                f.write(f"  - {format_player_id(event.player_id)} ({speaker_name}) ({speaker_role}) 警上发言：\"{event.content}\"\n")
                        
                        # 显示投票
                        votes_dict = {}  # {voter_id: target_id}
                        for event in sheriff_events:
                            if event.event_type == "sheriff_vote":
                                if isinstance(event.content, dict):
                                    target_id = event.content.get("target_id")
                                    if target_id:
                                        votes_dict[event.player_id] = target_id
                        
                        if votes_dict:
                            # 统计每个候选人的得票
                            vote_counts = {}
                            for voter_id, target_id in votes_dict.items():
                                vote_counts[target_id] = vote_counts.get(target_id, 0) + 1
                            
                            for target_id, count in vote_counts.items():
                                target = next((p for p in players if p.player_id == target_id), None)
                                target_name = target.name if target else format_player_id(target_id)
                                f.write(f"  - {format_player_id(target_id)} ({target_name}) 获得 {count} 票\n")
                        
                        # 显示当选结果
                        for event in sheriff_events:
                            if event.event_type == "sheriff_elected":
                                sheriff = next((p for p in players if p.player_id == event.player_id), None)
                                sheriff_name = sheriff.name if sheriff else format_player_id(event.player_id)
                                f.write(f"  → {format_player_id(event.player_id)} ({sheriff_name}) 当选警长\n")
                        
                        # 显示警长竞选结果播报
                        for event in sheriff_events:
                            if event.event_type == "sheriff_election_announcement":
                                f.write(f"  {event.content}\n")
                    
                    # 显示首夜遗言（phase 为 "last_words"）
                    last_words_events_first_night = [e for e in game_state.game_history 
                                                     if e.round_number == round_num and e.phase == "last_words"]
                    for event in last_words_events_first_night:
                        last_words_player = next((p for p in players if p.player_id == event.player_id), None)
                        last_words_role = last_words_player.role.name if last_words_player else "未知"
                        last_words_name = last_words_player.name if last_words_player else format_player_id(event.player_id)
                        f.write(f"  [遗言] {format_player_id(event.player_id)} ({last_words_name}) ({last_words_role}): \"{event.content}\"\n")
                    
                    f.write("\n")
                
                # 白天阶段
                day_events = [e for e in game_state.game_history 
                            if e.round_number == round_num and e.phase == "day"]
                if day_events:
                    f.write("Day:\n")
                    # 显示当前轮次的存活玩家信息
                    alive_info_events = [e for e in day_events if e.event_type == "alive_info"]
                    if alive_info_events:
                        alive_info_event = alive_info_events[0]  # 每个轮次应该只有一个
                        if isinstance(alive_info_event.content, dict):
                            alive_player_ids = alive_info_event.content.get("alive_players", [])
                            dead_player_ids = alive_info_event.content.get("dead_players", [])
                            if alive_player_ids:
                                alive_display = ", ".join([format_player_id(pid) for pid in alive_player_ids])
                                f.write(f"  [存活玩家（{len(alive_player_ids)}人）] {alive_display}\n")
                            if dead_player_ids:
                                dead_display = ", ".join([format_player_id(pid) for pid in dead_player_ids])
                                f.write(f"  [已死亡玩家（{len(dead_player_ids)}人）] {dead_display}\n")
                    # 先显示上帝播报的死亡信息（首轮）
                    death_announcements = [e for e in day_events if e.event_type == "death_announcement"]
                    for event in death_announcements:
                        if event.content:
                            # 如果内容已经包含[上帝播报]，直接使用；否则添加前缀
                            if "[上帝播报]" in str(event.content):
                                f.write(f"  {event.content}\n")
                            else:
                                f.write(f"  [上帝播报] {event.content}\n")
                    
                    # 显示警徽转移事件（可能来自上一轮的投票阶段）
                    # 检查上一轮的投票阶段是否有警徽转移
                    if round_num > 1:
                        prev_round_voting_events = [e for e in game_state.game_history 
                                                   if e.round_number == round_num - 1 and e.phase == "voting"]
                        badge_transfers = [e for e in prev_round_voting_events if e.event_type == "sheriff_badge_transferred"]
                        for event in badge_transfers:
                            if event.content:
                                f.write(f"  [警徽转移] {event.content}\n")
                        badge_lost = [e for e in prev_round_voting_events if e.event_type == "sheriff_badge_lost"]
                        for event in badge_lost:
                            if event.content:
                                f.write(f"  [警徽消失] {event.content}\n")
                    
                    # 也检查当前轮次的白天阶段是否有警徽转移（来自夜晚阶段）
                    badge_transfers_day = [e for e in day_events if e.event_type == "sheriff_badge_transferred"]
                    for event in badge_transfers_day:
                        if event.content:
                            f.write(f"  [警徽转移] {event.content}\n")
                    badge_lost_day = [e for e in day_events if e.event_type == "sheriff_badge_lost"]
                    for event in badge_lost_day:
                        if event.content:
                            f.write(f"  [警徽消失] {event.content}\n")
                    # 再显示发言顺序信息，并按发言顺序显示发言内容
                    speech_order_events = [e for e in day_events if e.event_type == "speech_order"]
                    speech_order_list = None
                    for event in speech_order_events:
                        if isinstance(event.content, dict):
                            reason = event.content.get("reason", "")
                            if reason:
                                f.write(f"  [发言顺序] {reason}\n")
                            
                            # 获取发言顺序列表
                            speech_order_list = event.content.get("speech_order", [])
                    
                    # 按发言顺序显示发言内容（如果有speech_order，按顺序显示；否则按事件顺序）
                    speech_events = [e for e in day_events if e.event_type == "speech"]
                    if speech_order_list:
                        # 按照记录的发言顺序显示
                        speech_dict = {e.player_id: e for e in speech_events}
                        for player_id in speech_order_list:
                            if player_id in speech_dict:
                                event = speech_dict[player_id]
                                speaker = next((p for p in players if p.player_id == event.player_id), None)
                                speaker_name = speaker.name if speaker else format_player_id(event.player_id)
                                speaker_role = speaker.role.name if speaker else "未知"
                                sheriff_marker = " [警长]" if speaker and speaker.is_sheriff else ""
                                f.write(f"  - {format_player_id(event.player_id)} ({speaker_name}) ({speaker_role}){sheriff_marker}: \"{event.content}\"\n")
                    else:
                        # 没有记录顺序，按事件顺序显示
                        for event in speech_events:
                            speaker = next((p for p in players if p.player_id == event.player_id), None)
                            speaker_name = speaker.name if speaker else format_player_id(event.player_id)
                            speaker_role = speaker.role.name if speaker else "未知"
                            sheriff_marker = " [警长]" if speaker and speaker.is_sheriff else ""
                            f.write(f"  - {format_player_id(event.player_id)} ({speaker_name}) ({speaker_role}){sheriff_marker}: \"{event.content}\"\n")
                    f.write("\n")
                
                # 投票阶段
                voting_events = [e for e in game_state.game_history 
                               if e.round_number == round_num and e.phase == "voting"]
                if voting_events:
                    f.write("Voting:\n")
                    votes = {}  # {target_id: [voter_ids]}
                    vote_details = []  # [(voter_id, target_id)]
                    
                    for event in voting_events:
                        if event.event_type == "vote":
                            if isinstance(event.content, dict):
                                target_id = event.content.get("target_id")
                                voter_id = event.player_id
                                if target_id:
                                    if target_id not in votes:
                                        votes[target_id] = []
                                    votes[target_id].append(voter_id)
                                    vote_details.append((voter_id, target_id))
                    
                    # 显示每个玩家的投票选择
                    if vote_details:
                        for voter_id, target_id in sorted(vote_details, key=lambda x: x[0]):
                            voter = next((p for p in players if p.player_id == voter_id), None)
                            voter_name = voter.name if voter else format_player_id(voter_id)
                            voter_role = voter.role.name if voter else "未知"
                            target = next((p for p in players if p.player_id == target_id), None)
                            target_name = target.name if target else format_player_id(target_id)
                            sheriff_marker = " [警长，1.5票]" if voter and voter.is_sheriff else ""
                            f.write(f"  - {format_player_id(voter_id)} ({voter_name}) ({voter_role}){sheriff_marker} 投票给：{format_player_id(target_id)} ({target_name})\n")
                    
                    # 统计汇总（得票播报）- 必须显示，即使 votes 为空也要显示提示
                    if votes:
                        f.write("\n  [得票统计]\n")
                        for target_id, voters in sorted(votes.items(), key=lambda x: len(x[1]), reverse=True):
                            target = next((p for p in players if p.player_id == target_id), None)
                            target_name = target.name if target else format_player_id(target_id)
                            vote_count = len(voters)
                            # 检查是否有警长投票（需要检查实际投票权重）
                            sheriff_vote_count = sum(0.5 for vid in voters 
                                                    if next((p for p in players if p.player_id == vid and p.is_sheriff), None))
                            if sheriff_vote_count > 0:
                                vote_count = vote_count - sheriff_vote_count * 2 + sheriff_vote_count  # 调整为1.5票
                                f.write(f"    {format_player_id(target_id)} ({target_name}): {vote_count:.1f}票\n")
                            else:
                                f.write(f"    {format_player_id(target_id)} ({target_name}): {vote_count}票\n")
                    elif vote_details:
                        # 如果有投票但没有统计到 votes 中，至少显示提示
                        f.write("\n  [得票统计] 无有效投票\n")
                    
                    # 被淘汰的玩家（死亡信息播报）- 必须显示
                    eliminated = [e for e in voting_events if e.event_type == "death"]
                    if eliminated:
                        for event in eliminated:
                            eliminated_player = next((p for p in players if p.player_id == event.player_id), None)
                            eliminated_role = eliminated_player.role.name if eliminated_player else "未知"
                            eliminated_name = eliminated_player.name if eliminated_player else format_player_id(event.player_id)
                            if isinstance(event.content, dict):
                                votes_received = event.content.get("votes", "")
                                f.write(f"  [死亡信息] {format_player_id(event.player_id)} ({eliminated_name}) ({eliminated_role}) 被投票淘汰（获得{votes_received}票）\n")
                            else:
                                content_str = str(event.content) if event.content else ""
                                if "获得" in content_str:
                                    f.write(f"  [死亡信息] {format_player_id(event.player_id)} ({eliminated_name}) ({eliminated_role}) {content_str}\n")
                                else:
                                    f.write(f"  [死亡信息] {format_player_id(event.player_id)} ({eliminated_name}) ({eliminated_role}) 被投票淘汰\n")
                    
                    # 显示特殊技能触发（猎人开枪、狼王开枪、白痴翻牌）
                    hunter_shots = [e for e in voting_events if e.event_type == "hunter_shot"]
                    for event in hunter_shots:
                        f.write(f"  → [猎人开枪] {format_player_id(event.player_id)} {event.content}\n")
                    
                    wolf_king_shots = [e for e in voting_events if e.event_type == "wolf_king_shot"]
                    for event in wolf_king_shots:
                        f.write(f"  → [狼王开枪] {format_player_id(event.player_id)} {event.content}\n")
                    
                    idiot_reveals = [e for e in voting_events if e.event_type == "idiot_revealed"]
                    for event in idiot_reveals:
                        f.write(f"  → [白痴翻牌] {format_player_id(event.player_id)} 翻牌免死，失去投票权但保留发言权\n")
                    
                    # 显示投票阶段的警徽转移事件
                    badge_transfers_voting = [e for e in voting_events if e.event_type == "sheriff_badge_transferred"]
                    for event in badge_transfers_voting:
                        if event.content:
                            f.write(f"  → [警徽转移] {event.content}\n")
                    badge_lost_voting = [e for e in voting_events if e.event_type == "sheriff_badge_lost"]
                    for event in badge_lost_voting:
                        if event.content:
                            f.write(f"  → [警徽消失] {event.content}\n")
                    
                    # 显示遗言信息（投票阶段的遗言）
                    last_words_events = [e for e in voting_events if e.event_type == "last_words"]
                    if last_words_events:
                        for event in last_words_events:
                            last_words_player = next((p for p in players if p.player_id == event.player_id), None)
                            last_words_role = last_words_player.role.name if last_words_player else "未知"
                            last_words_name = last_words_player.name if last_words_player else format_player_id(event.player_id)
                            f.write(f"  [遗言] {format_player_id(event.player_id)} ({last_words_name}) ({last_words_role}): \"{event.content}\"\n")
                    
                    f.write("\n")
        
            # 最终结果
            f.write(f"\n{'='*60}\n")
            f.write("游戏结果\n")
            f.write(f"{'='*60}\n")
            f.write(f"{game_state.game_result}\n")
            f.write("\n最终存活玩家：\n")
            for player in game_state.alive_players:
                sheriff_marker = " [警长]" if player.is_sheriff else ""
                f.write(f"  {format_player_id(player.player_id)} ({player.name}) - {player.role.name}{sheriff_marker}\n")
        
        logger.info(f"游戏复盘（文本）已保存到: {filepath}")
        return filepath

