"""
前端UI - 使用Streamlit展示游戏进程
"""
import streamlit as st
import json
import asyncio
import sys
import os
from pathlib import Path

# 添加项目路径（从ui目录回到项目根目录）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 延迟导入游戏引擎（仅在需要时导入）
try:
    from panda_werewolf.core.game_engine import GameEngine
    from panda_werewolf.utils.game_replay import GameReplaySaver
    from panda_werewolf.config import get_config
    GAME_ENGINE_AVAILABLE = True
except ImportError as e:
    GAME_ENGINE_AVAILABLE = False
    IMPORT_ERROR = str(e)


def get_replay_dir():
    """获取复盘目录路径"""
    if GAME_ENGINE_AVAILABLE:
        try:
            config = get_config()
            replay_path = config.game.replay_save_path
            if os.path.isabs(replay_path):
                return Path(replay_path)
            else:
                return project_root / replay_path
        except Exception:
            pass
    # 默认路径
    return project_root / "replays"


def load_latest_replay():
    """加载最新的复盘文件"""
    replay_dir = get_replay_dir()
    if not replay_dir.exists():
        return None
    
    json_files = list(replay_dir.glob("replay_*.json"))
    if not json_files:
        return None
    
    latest_file = max(json_files, key=lambda p: p.stat().st_mtime)
    with open(latest_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def list_all_replays():
    """列出所有复盘文件"""
    replay_dir = get_replay_dir()
    if not replay_dir.exists():
        return []
    
    json_files = list(replay_dir.glob("replay_*.json"))
    # 按修改时间排序，最新的在前
    json_files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return json_files


def load_replay_by_filename(filename: str):
    """根据文件名加载复盘文件"""
    replay_dir = get_replay_dir()
    filepath = replay_dir / filename
    if not filepath.exists():
        return None
    
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def format_player_id(player_id: int) -> str:
    """格式化玩家ID为中文显示"""
    return f"{player_id}号玩家"


def format_role_name(role_name: str) -> str:
    """格式化角色名称"""
    role_icons = {
        "狼人": "🐺",
        "狼王": "👑🐺",
        "村民": "👤",
        "预言家": "🔮",
        "女巫": "🧪",
        "猎人": "🔫",
        "白痴": "🤡"
    }
    return f"{role_icons.get(role_name, '❓')} {role_name}"


def get_sheriff_at_round(replay_data: dict, round_num: int) -> int:
    """
    获取指定轮次时的警长ID
    
    Args:
        replay_data: 复盘数据
        round_num: 轮次编号
    
    Returns:
        警长ID，如果没有则返回None
    """
    sheriff_id = None
    
    # 遍历历史事件，追踪警长变化（按照时间顺序）
    for event in replay_data.get("game_history", []):
        event_round = event.get("round_number", 0)
        # 只处理该轮次之前或该轮次的事件
        if event_round > round_num:
            break
        
        event_type = event.get("event_type", "")
        if event_type == "sheriff_elected":
            # 警长当选
            sheriff_id = event.get("player_id")
        elif event_type == "sheriff_badge_transferred":
            # 警徽转移（警长死亡后移交给新警长）
            sheriff_id = event.get("player_id")
    
    return sheriff_id


def format_night_action(event: dict) -> str:
    """格式化夜晚行动，返回友好的显示文本"""
    event_type = event.get("event_type", "")
    content = event.get("content", {})
    player_id = event.get("player_id")
    
    # 处理狼人讨论
    if event_type == "night_action" and isinstance(content, dict):
        action_type = content.get("action_type", "")
        
        if action_type == "werewolf_discussion":
            werewolf_ids = content.get("werewolf_ids", [])
            discussions = content.get("discussions", [])
            final_target = content.get("final_target_id")
            
            # 构建HTML格式的显示内容，提高可读性
            html_parts = []
            
            # 标题
            werewolf_text = "、".join([f"{w}号" for w in werewolf_ids])
            html_parts.append('<div style="background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%); color: white; padding: 12px; border-radius: 8px; margin-bottom: 15px;">')
            html_parts.append(f'<h3 style="margin: 0; color: white;">🐺 狼人团队讨论</h3>')
            html_parts.append(f'<p style="margin: 5px 0 0 0; font-size: 0.9em; opacity: 0.9;">参与狼人：{werewolf_text}</p>')
            html_parts.append('</div>')
            
            # 分组讨论（按轮次）
            round_discussions = {}
            has_round_info = False
            
            for disc in discussions:
                # 尝试获取轮次信息
                round_num = disc.get("discussion_round")
                if round_num is None:
                    round_num = 1  # 默认第一轮
                else:
                    has_round_info = True
                    
                if round_num not in round_discussions:
                    round_discussions[round_num] = []
                round_discussions[round_num].append(disc)
            
            # 现在只有一轮讨论，不需要分轮次
            # 将所有讨论合并到第一轮（如果没有轮次信息）
            if not has_round_info:
                round_discussions = {1: discussions}
            
            # 显示讨论（按发言顺序）
            for round_num in sorted(round_discussions.keys()):
                # 每个狼人的发言（按顺序显示）
                for disc in round_discussions[round_num]:
                    w_id = disc.get("werewolf_id", "?")
                    opinion = disc.get("opinion", "")
                    target_id = disc.get("target_id")
                    
                    html_parts.append('<div style="background-color: #fff5f5; border-left: 4px solid #DC143C; padding: 12px; margin: 10px 0; border-radius: 4px;">')
                    html_parts.append(f'<div style="font-weight: bold; color: #8B0000; margin-bottom: 8px;">🐺 {w_id}号玩家：</div>')
                    
                    if opinion:
                        # 显示发言内容
                        html_parts.append(f'<div style="color: #333; line-height: 1.6; margin-bottom: 8px; white-space: pre-wrap;">{opinion}</div>')
                    
                    if target_id:
                        # 显示建议目标
                        html_parts.append(f'<div style="background-color: #ffe6e6; padding: 6px 10px; border-radius: 4px; margin-top: 8px;">')
                        html_parts.append(f'<span style="font-weight: bold; color: #8B0000;">🎯 建议攻击：</span>')
                        html_parts.append(f'<span style="font-weight: bold; color: #DC143C; font-size: 1.1em;">{target_id}号玩家</span>')
                        html_parts.append('</div>')
                    
                    html_parts.append('</div>')
            
            # 最终决定（更突出显示）
            if final_target:
                html_parts.append('<div style="margin-top: 20px;">')
                html_parts.append('<div style="background: linear-gradient(135deg, #FFD700 0%, #FFA500 100%); color: #8B0000; padding: 15px; border-radius: 8px; text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">')
                html_parts.append('<div style="font-size: 1.1em; font-weight: bold; margin-bottom: 5px;">✅ 最终决定</div>')
                html_parts.append(f'<div style="font-size: 1.3em; font-weight: bold;">攻击 {final_target}号玩家</div>')
                html_parts.append('</div>')
                html_parts.append('</div>')
            
            return "".join(html_parts)
        
        elif action_type == "attack":
            target_id = content.get("target_id")
            werewolf_ids = content.get("werewolf_ids", [])
            werewolf_text = "、".join([f"{w}号" for w in werewolf_ids])
            return f"**🐺 狼人攻击**：{werewolf_text} 攻击了 {target_id}号玩家"
        
        elif action_type == "check":
            target_id = content.get("target_id")
            result = content.get("result", "未知")
            result_icon = "🐺" if result == "狼人" else "✅"
            return f"**🔮 预言家查验**：{player_id}号玩家查验了 {target_id}号玩家，结果：{result_icon} {result}"
        
        elif action_type == "save":
            target_id = content.get("target_id")
            return f"**🧪 女巫救人**：{player_id}号玩家使用解药救了 {target_id}号玩家"
        
        elif action_type == "poison":
            target_id = content.get("target_id")
            return f"**☠️ 女巫毒人**：{player_id}号玩家使用毒药毒了 {target_id}号玩家"
    
    # 处理死亡事件（夜晚阶段的死亡）
    if event_type == "death":
        death_content = content if isinstance(content, str) else str(content)
        # 如果content中没有玩家ID信息，从player_id字段获取
        if player_id and death_content:
            # 检查content中是否已包含玩家ID
            if f"{player_id}号" not in death_content:
                return f"**💀 死亡**：{format_player_id(player_id)} {death_content}"
            else:
                return f"**💀 死亡**：{death_content}"
        elif player_id:
            return f"**💀 死亡**：{format_player_id(player_id)} {death_content}"
        else:
            return f"**💀 死亡**：{death_content}"
    
    # 如果不是字典格式，直接返回字符串
    if isinstance(content, str):
        return content
    elif isinstance(content, dict):
        # 尝试提取关键信息
        return str(content)
    
    return str(content)


def format_night_phase(events: list) -> list:
    """格式化夜晚阶段的所有事件，返回格式化的文本列表"""
    formatted_events = []
    
    for event in events:
        formatted = format_night_action(event)
        if formatted:
            formatted_events.append(formatted)
    
    return formatted_events


def main():
    st.set_page_config(
        page_title="AI狼人杀游戏",
        page_icon="🐺",
        layout="wide"
    )
    
    st.title("🐺 AI狼人杀游戏 - 实时观战")
    st.markdown("---")
    
    # 侧边栏
    with st.sidebar:
        st.header("游戏控制")
        
        num_players = st.selectbox("玩家数量", [12, 9], index=0, help="默认12人局：4民、4狼、预女猎白")
        
        if st.button("开始新游戏", type="primary", use_container_width=True, disabled=not GAME_ENGINE_AVAILABLE):
            if GAME_ENGINE_AVAILABLE:
                st.session_state.game_running = True
                st.session_state.game_engine = None
                st.session_state.game_history = []
            else:
                # 只在用户点击时才显示错误提示
                st.error("❌ 无法运行游戏：缺少游戏引擎依赖模块（panda_common）")
                st.info("💡 提示：查看复盘功能不受影响，可以正常使用")
        
        st.markdown("---")
        st.header("复盘")
        
        # 列出所有复盘文件供选择
        replay_files = list_all_replays()
        if replay_files:
            # 创建文件选择列表（显示文件名和修改时间）
            file_options = {}
            for f in replay_files:
                mtime = f.stat().st_mtime
                from datetime import datetime
                time_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
                display_name = f"{f.name} ({time_str})"
                file_options[display_name] = f.name
            
            if file_options:
                selected_display = st.selectbox(
                    "选择复盘文件",
                    options=list(file_options.keys()),
                    index=0,
                    help="选择要查看的复盘文件"
                )
                
                if st.button("加载复盘", use_container_width=True):
                    selected_file = file_options[selected_display]
                    replay_data = load_replay_by_filename(selected_file)
            if replay_data:
                st.session_state.replay_data = replay_data
                st.session_state.replay_filename = selected_file
                st.success("复盘加载成功！")
            else:
                st.error("加载复盘文件失败")
        else:
            st.warning("未找到复盘文件")
        
        if "replay_data" in st.session_state:
            filename = st.session_state.get("replay_filename", "未知")
            st.info(f"已加载: {filename}")
    
    # 依赖检查（不显示警告，仅在需要时提示）
    # 查看复盘不需要游戏引擎，所以不需要显示警告
    
    # 主内容区
    if "game_running" in st.session_state and st.session_state.game_running:
        if not GAME_ENGINE_AVAILABLE:
            st.error("无法运行游戏：缺少必要的依赖模块")
            st.session_state.game_running = False
        else:
            # 运行游戏
            if st.session_state.game_engine is None:
                with st.spinner("正在初始化游戏..."):
                    engine = GameEngine(num_players=num_players)
                    engine.initialize_game()
                    st.session_state.game_engine = engine
                    st.session_state.game_history = []
        
        if not GAME_ENGINE_AVAILABLE:
            st.stop()
            
        engine = st.session_state.game_engine
        
        # 显示当前游戏状态
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("当前轮次", engine.game_state.round_number)
        with col2:
            alive_count = len(engine.game_state.alive_players)
            st.metric("存活玩家", f"{alive_count}/{num_players}")
        with col3:
            phase_names = {
                "night": "🌙 夜晚",
                "day": "☀️ 白天",
                "voting": "🗳️ 投票",
                "sheriff_election": "👑 警长竞选",
                "last_words": "💬 遗言"
            }
            st.metric("当前阶段", phase_names.get(engine.game_state.phase, engine.game_state.phase))
        
        # 显示玩家状态
        st.markdown("### 📊 玩家状态")
        cols = st.columns(min(6, num_players))
        
        for idx, player in enumerate(engine.players):
            col_idx = idx % len(cols)
            with cols[col_idx]:
                status = "🟢 存活" if player.alive else "🔴 死亡"
                sheriff = "👑" if player.is_sheriff else ""
                idiot_status = "⚠️ 失去投票权" if (player.role.name == "白痴" and player.idiot_revealed) else ""
                
                card_color = "🟢" if player.alive else "🔴"
                st.markdown(f"""
                <div style="border: 2px solid {'green' if player.alive else 'red'}; 
                           padding: 10px; margin: 5px 0; border-radius: 5px;">
                    <b>{format_player_id(player.player_id)}</b> {sheriff}<br>
                    {format_role_name(player.role.name)}<br>
                    {status} {idiot_status}
                </div>
                """, unsafe_allow_html=True)
        
        # 显示游戏历史
        if engine.game_state.game_history:
            st.markdown("### 📜 游戏历史")
            latest_events = engine.game_state.game_history[-20:]  # 显示最近20个事件
            
            for event in latest_events:
                event_type_names = {
                    "night_action": "🌙 夜晚行动",
                    "death": "💀 死亡",
                    "speech": "💬 发言",
                    "vote": "🗳️ 投票",
                    "sheriff_candidate": "👑 竞选警长",
                    "sheriff_speech": "💬 警上发言",
                    "sheriff_vote": "🗳️ 警长投票",
                    "sheriff_elected": "👑 当选警长",
                    "speech_order": "📋 发言顺序",
                    "idiot_revealed": "🤡 白痴发动技能",
                    "hunter_shot": "🔫 猎人开枪",
                    "last_words": "💬 遗言"
                }
                
                event_icon = event_type_names.get(event.event_type, "📌")
                player_info = format_player_id(event.player_id) if event.player_id else "系统"
                content = event.content if isinstance(event.content, str) else str(event.content)
                
                st.markdown(f"**{event_icon} [{event.phase}]** Round {event.round_number} - {player_info}: {content}")
        
        # 自动运行下一步（如果有的话）
        if st.button("执行下一步", use_container_width=True):
            # 这里需要异步运行游戏，简化版本
            st.info("游戏运行功能需要异步执行，请使用命令行运行游戏，然后在此查看复盘")
    
    elif "replay_data" in st.session_state:
        # 显示复盘
        replay = st.session_state.replay_data
        
        st.markdown("### 📖 游戏复盘")
        player_lookup = {p.get("player_id"): p for p in replay.get("players", [])}
        
        # 显示基本信息
        game_info = replay.get("game_info", {})
        col1, col2 = st.columns(2)
        with col1:
            st.metric("总轮次", game_info.get("total_rounds", replay.get("total_rounds", 0)))
        with col2:
            game_result = game_info.get("game_result", replay.get("game_result", "未知"))
            st.metric("游戏结果", game_result if game_result != "未知" else game_info.get("game_result", "未知"))
        
        # 显示玩家信息
        st.markdown("### 👥 玩家信息")
        for player in replay.get("players", []):
            role = format_role_name(player.get("role", "未知"))
            # 使用final_status字段，如果没有则使用alive字段
            final_status = player.get("final_status", player.get("alive", False))
            # final_status可能是字符串"alive"/"dead"或布尔值
            if isinstance(final_status, str):
                is_alive = final_status.lower() == "alive"
            else:
                is_alive = bool(final_status)
            status = "🟢 存活" if is_alive else "🔴 死亡"
            st.markdown(f"**{format_player_id(player.get('player_id'))}**: {role} - {status}")
        
        # 显示游戏结束判定理由
        game_result = game_info.get("game_result", replay.get("game_result", ""))
        if game_result and game_result != "未知":
            st.markdown("### 🏁 游戏结束")
            # 优先判断"狼人阵营胜利"，因为"好人阵营胜利"的判定理由中可能也包含"好人"字样
            if "狼人阵营胜利" in game_result:
                result_type = "🐺 狼人阵营胜利"
            elif "好人阵营胜利" in game_result:
                result_type = "✅ 好人阵营胜利"
            elif "狼人" in game_result and "胜利" in game_result:
                result_type = "🐺 狼人阵营胜利"
            elif "好人" in game_result and "胜利" in game_result:
                result_type = "✅ 好人阵营胜利"
            else:
                result_type = "🏁 游戏结束"
            st.success(f"**{result_type}**")
            st.info(f"**判定理由**：{game_result}")
        
        # 显示轮次信息
        st.markdown("### 📚 轮次详情")
        
        total_rounds = game_info.get("total_rounds", replay.get("total_rounds", 0))
        game_result = game_info.get("game_result", replay.get("game_result", ""))
        
        for round_data in replay.get("rounds", []):
            round_num = round_data.get("round", 0)
            is_last_round = (round_num == total_rounds)
            with st.expander(f"Round {round_num}" + (" 🏁" if is_last_round and game_result else ""), expanded=False):
                phases = round_data.get("phases", {})
                
                # 统计本轮淘汰与遗言
                elimination_entries = []
                voting_events = phases.get("voting") or []
                if voting_events:
                    last_words_map = {}
                    for event in voting_events:
                        if event.get("event_type") == "last_words" and event.get("player_id"):
                            last_words_map[event["player_id"]] = event.get("content", "")
                    for event in voting_events:
                        if event.get("event_type") == "death" and event.get("player_id"):
                            player_id = event["player_id"]
                            player_info = player_lookup.get(player_id, {})
                            role_name = player_info.get("role", "未知")
                            elimination_entries.append({
                                "player_id": player_id,
                                "player_name": format_player_id(player_id),
                                "role": role_name,
                                "reason": event.get("content", ""),
                                "last_words": last_words_map.get(player_id)
                            })
                
                # 显示当前轮次的存活玩家信息（从day阶段的事件中获取）
                if phases.get("day"):
                    for event in phases["day"]:
                        if event.get("event_type") == "alive_info":
                            content = event.get("content", {})
                            if isinstance(content, dict):
                                alive_players = content.get("alive_players", [])
                                dead_players = content.get("dead_players", [])
                                if alive_players or dead_players:
                                    st.markdown("#### 👥 当前存活情况")
                                    col1, col2 = st.columns(2)
                                    with col1:
                                        if alive_players:
                                            alive_text = "、".join([f"{p}号" for p in alive_players])
                                            st.success(f"🟢 **存活玩家（{len(alive_players)}人）**：{alive_text}")
                                    with col2:
                                        if dead_players:
                                            dead_text = "、".join([f"{p}号" for p in dead_players])
                                            st.error(f"🔴 **已死亡玩家（{len(dead_players)}人）**：{dead_text}")
                
                # 夜晚阶段
                if phases.get("night"):
                    st.markdown("#### 🌙 夜晚阶段")
                    night_events = format_night_phase(phases["night"])
                    for formatted_text in night_events:
                        # 检查是否是HTML格式（狼人讨论会返回HTML）
                        if formatted_text.startswith('<div'):
                            # 直接渲染HTML（狼人讨论已经有完整的HTML格式）
                            st.markdown(formatted_text, unsafe_allow_html=True)
                        else:
                            # 其他夜晚行动使用信息框显示
                            st.markdown(f'<div style="background-color: #f0f2f6; padding: 15px; border-radius: 8px; margin: 10px 0;">{formatted_text}</div>', unsafe_allow_html=True)
                
                # 警长竞选
                if phases.get("special"):
                    st.markdown("#### 👑 警长竞选")
                    sheriff_events = phases["special"]
                    
                    # 收集所有候选人和他们的发言、投票
                    candidates = []
                    speeches = {}  # {player_id: speech_content}
                    votes_dict = {}  # {voter_id: target_id}
                    elected_sheriff = None
                    
                    # 先遍历一遍，收集所有信息
                    for event in sheriff_events:
                        event_type = event.get("event_type", "")
                        player_id = event.get("player_id")
                        
                        if event_type == "sheriff_candidate":
                            if player_id not in candidates:
                                candidates.append(player_id)
                        elif event_type == "sheriff_speech":
                            content = event.get("content", "")
                            if isinstance(content, str):
                                speeches[player_id] = content
                        elif event_type == "sheriff_vote":
                            content = event.get("content", {})
                            if isinstance(content, dict):
                                target_id = content.get("target_id")
                                if target_id:
                                    votes_dict[player_id] = target_id
                        elif event_type == "sheriff_elected":
                            elected_sheriff = player_id
                    
                    # 按顺序显示：1. 候选人 2. 发言 3. 投票 4. 结果
                    if candidates:
                        st.markdown("**📋 候选人：**")
                        for candidate_id in candidates:
                            st.markdown(f"  - **{candidate_id}号玩家** 竞选警长")
                    
                    if speeches:
                        st.markdown("**💬 警上发言：**")
                        # 按候选人顺序显示发言（如果有对应发言）
                        for candidate_id in candidates:
                            if candidate_id in speeches:
                                st.markdown(f"**{candidate_id}号玩家** 警上发言：")
                                st.markdown(f'<div style="background-color: #fff9e6; padding: 12px; border-left: 4px solid #ffa500; border-radius: 4px; margin: 8px 0; white-space: pre-wrap;">{speeches[candidate_id]}</div>', unsafe_allow_html=True)
                    
                    if votes_dict:
                        st.markdown("**📊 投票详情：**")
                        # 按投票者排序显示
                        for voter_id in sorted(votes_dict.keys()):
                            target_id = votes_dict[voter_id]
                            st.markdown(f"  - **{voter_id}号玩家** 投票给 **{target_id}号玩家**")
                        
                        # 统计得票
                        vote_counts = {}
                        for voter_id, target_id in votes_dict.items():
                            vote_counts[target_id] = vote_counts.get(target_id, 0) + 1
                        
                        st.markdown("**📈 得票统计：**")
                        for target_id, count in sorted(vote_counts.items(), key=lambda x: x[1], reverse=True):
                            st.markdown(f"  - **{target_id}号玩家**：{count}票")
                    
                    # 显示当选结果
                    if elected_sheriff:
                        st.success(f"**✅ {elected_sheriff}号玩家当选警长**")
                
                # 白天阶段
                if phases.get("day"):
                    st.markdown("#### ☀️ 白天阶段")
                    # 获取该轮次的警长ID
                    sheriff_id = get_sheriff_at_round(replay, round_num)
                    
                    for event in phases["day"]:
                        event_type = event.get("event_type", "")
                        player_id = event.get("player_id")
                        content = event.get("content", "")
                        
                        if event_type == "speech":
                            # 完整显示发言内容，使用更好的格式
                            player_name = format_player_id(player_id)
                            # 如果是警长，添加警长标记
                            if sheriff_id and player_id == sheriff_id:
                                player_name += " [警长]"
                            st.markdown(f"**{player_name}** 发言：")
                            st.markdown(f'<div style="background-color: #f9f9f9; padding: 12px; border-left: 4px solid #1f77b4; border-radius: 4px; margin: 8px 0; white-space: pre-wrap;">{content}</div>', unsafe_allow_html=True)
                        elif event_type == "death_announcement":
                            # 显示死亡播报
                            if isinstance(content, str):
                                # 将多行内容格式化显示
                                formatted_content = content.replace('\n', '<br>')
                                st.markdown(f'<div style="background-color: #fff3cd; padding: 12px; border-left: 4px solid #ffc107; border-radius: 4px; margin: 8px 0;">💀 {formatted_content}</div>', unsafe_allow_html=True)
                        elif event_type == "speech_order":
                            # 显示发言顺序
                            if isinstance(content, dict):
                                reason = content.get("reason", "")
                                if reason:
                                    st.caption(f"📋 {reason}")
                
                # 投票阶段
                if phases.get("voting"):
                    st.markdown("#### 🗳️ 投票阶段")
                    votes = []
                    hunter_shots = []
                    wolf_king_shots = []
                    idiot_reveals = []
                    
                    for event in phases["voting"]:
                        event_type = event.get("event_type", "")
                        
                        if event_type == "vote":
                            content = event.get("content", {})
                            if isinstance(content, dict):
                                voter_id = event.get('player_id')
                                target_id = content.get('target_id')
                                votes.append((voter_id, target_id))
                        
                        elif event_type == "hunter_shot":
                            player_id = event.get('player_id')
                            content = event.get("content", "")
                            hunter_shots.append((player_id, content))
                        
                        elif event_type == "wolf_king_shot":
                            player_id = event.get('player_id')
                            content = event.get("content", "")
                            wolf_king_shots.append((player_id, content))
                        
                        elif event_type == "idiot_revealed":
                            player_id = event.get('player_id')
                            idiot_reveals.append(player_id)
                    
                    # 显示投票
                    if votes:
                        st.markdown("**📊 投票详情：**")
                        for voter_id, target_id in votes:
                                st.text(f"  - {format_player_id(voter_id)} 投票给 {format_player_id(target_id)}")
                    
                    # 显示猎人开枪
                    for player_id, content in hunter_shots:
                        st.success(f"**🔫 猎人开枪**：{format_player_id(player_id)} {content}")
                    
                    # 显示狼王开枪
                    for player_id, content in wolf_king_shots:
                        st.warning(f"**👑🐺 狼王开枪**：{format_player_id(player_id)} {content}")
                    
                    # 显示白痴翻牌
                    for player_id in idiot_reveals:
                        st.info(f"**🤡 白痴翻牌**：{format_player_id(player_id)} 翻牌免死，失去投票权但保留发言权")
                
                if elimination_entries:
                    st.markdown("#### 🕯️ 本轮出局与遗言")
                    for entry in elimination_entries:
                        role_text = format_role_name(entry["role"]) if entry["role"] else "未知"
                        reason_text = entry["reason"] if isinstance(entry["reason"], str) else str(entry["reason"])
                        last_words_block = ""
                        if entry["last_words"]:
                            formatted_last_words = entry["last_words"].replace("\n", "<br>")
                            last_words_block = f"<div style='margin-top:8px;padding:10px;background-color:#fef8ec;border-radius:4px;'><b>遗言：</b>{formatted_last_words}</div>"
                        st.markdown(
                            f"""
                            <div style="background-color:#fff0f0;border-left:4px solid #d9534f;padding:12px;margin:8px 0;border-radius:6px;">
                                <div style="font-weight:bold;font-size:1.05em;">{entry['player_name']} · {role_text}</div>
                                <div style="color:#7f1d1d;margin-top:6px;">淘汰原因：{reason_text or '无'}</div>
                                {last_words_block}
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
                
                # 如果是最后一轮且游戏结束，显示游戏结束信息
                if is_last_round and game_result:
                    st.markdown("---")
                    st.markdown("#### 🏁 游戏结束")
                    # 优先判断"狼人阵营胜利"，因为"好人阵营胜利"的判定理由中可能也包含"好人"字样
                    if "狼人阵营胜利" in game_result:
                        result_type = "🐺 狼人阵营胜利"
                    elif "好人阵营胜利" in game_result:
                        result_type = "✅ 好人阵营胜利"
                    elif "狼人" in game_result and "胜利" in game_result:
                        result_type = "🐺 狼人阵营胜利"
                    elif "好人" in game_result and "胜利" in game_result:
                        result_type = "✅ 好人阵营胜利"
                    else:
                        result_type = "🏁 游戏结束"
                    st.success(f"**{result_type}**")
                    st.info(f"**判定理由**：{game_result}")
                    
                    # 显示最终存活玩家
                    st.markdown("**最终存活玩家：**")
                    final_alive = []
                    for player in replay.get("players", []):
                        final_status = player.get("final_status", player.get("alive", False))
                        if isinstance(final_status, str):
                            is_alive = final_status.lower() == "alive"
                        else:
                            is_alive = bool(final_status)
                        if is_alive:
                            role = format_role_name(player.get("role", "未知"))
                            sheriff = " [👑 警长]" if player.get("is_sheriff") else ""
                            final_alive.append(f"{format_player_id(player.get('player_id'))} - {role}{sheriff}")
                    
                    if final_alive:
                        for player_info in final_alive:
                            st.markdown(f"  - {player_info}")
                    else:
                        st.markdown("  - 无")
        
        # 显示新系统数据（如果存在）
        if "info_flow" in replay or "player_memories" in replay or "message_bus" in replay:
            st.markdown("---")
            st.markdown("### 🔍 新系统数据")
            
            with st.expander("📊 数据详情", expanded=False):
                if "message_bus" in replay:
                    message_bus = replay["message_bus"]
                    st.markdown("#### 📨 消息总线")
                    total_messages = message_bus.get("total_messages", 0)
                    st.metric("总消息数", total_messages)
                    
                    if "statistics" in message_bus:
                        stats = message_bus["statistics"]
                        st.json(stats)
                
                if "info_flow" in replay:
                    st.markdown("#### 📋 信息流")
                    info_flow = replay["info_flow"]
                    st.json(info_flow)
                
                if "player_memories" in replay:
                    st.markdown("#### 🧠 玩家记忆")
                    memories = replay["player_memories"]
                    for player_id, memory in memories.items():
                        with st.expander(f"玩家 {player_id} 的记忆"):
                            st.json(memory)
    
    else:
        # 欢迎页面
        st.markdown("""
        ## 欢迎来到AI狼人杀游戏！
        
        ### 功能说明
        
        1. **实时观战**: 在侧边栏点击"开始新游戏"来启动一局游戏
        2. **查看复盘**: 点击"加载最新复盘"来查看最近的游戏记录
        
        ### 当前配置
        
        - **默认12人局**: 预女猎白+狼王（4民、4狼、预女猎白）
        - **支持角色**: 狼人、狼王、村民、预言家、女巫、猎人、白痴
        - **游戏特性**: 
          - 狼人团队协商攻击目标
          - 警长竞选和发言顺序控制
          - 狼王开枪、猎人开枪、白痴翻牌等特殊技能
          - 完整的事件记录和复盘系统
          - 消息总线、玩家记忆等新系统数据
        
        ### 使用提示
        
        - 游戏会自动保存复盘文件到 `replays/` 目录
        - 可以在复盘文件中查看完整的游戏历史
        - 建议使用命令行运行完整游戏，然后在UI中查看复盘
        """)


if __name__ == "__main__":
    main()

