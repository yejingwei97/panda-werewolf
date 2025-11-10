"""
通用 Prompt 构建器
包含所有角色共用的功能：发言、投票、遗言、工具函数
"""
from typing import List, Dict, Any, Optional
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState
from ..core.base_rules import (
    BasePromptRules, PromptAnalyzer
)
from .role_knowledge import RolePromptKnowledge


def format_player_id(player_id: int) -> str:
    """格式化玩家ID为显示名称"""
    return f"{player_id}号玩家"


def build_role_strategy_text(player: Player, game_state: GameState) -> str:
    """
    生成角色与警长的思考引导文本（统一入口，调用各角色的方法）
    
    注意：这个函数返回的是"思考引导"版本（💭），用于 prompt 中的思考引导
    如果需要"基础/进阶策略"版本（💡 和 🔧），请使用 RolePromptKnowledge.build_role_strategy_text()
    """
    role_name = player.role.name
    parts: List[str] = []
    
    # 调用各角色的 get_thinking_guide() 方法
    if role_name == "预言家":
        from .prophet_prompts import ProphetPrompts
        parts.append(ProphetPrompts.get_thinking_guide())
    elif role_name == "女巫":
        from .witch_prompts import WitchPrompts
        parts.append(WitchPrompts.get_thinking_guide())
    elif role_name == "猎人":
        from .hunter_prompts import HunterPrompts
        parts.append(HunterPrompts.get_thinking_guide())
    elif role_name == "狼王":
        from .wolf_king_prompts import WolfKingPrompts
        parts.append(WolfKingPrompts.get_thinking_guide())
    elif role_name == "狼人":
        from .werewolf_prompts import WerewolfPrompts
        parts.append(WerewolfPrompts.get_thinking_guide())
    elif role_name == "白痴":
        parts.append(CommonPrompts.get_idiot_thinking_guide())
    elif role_name == "村民":
        parts.append(CommonPrompts.get_villager_thinking_guide())
    
    # 警长附加思考引导
    if getattr(player, "is_sheriff", False) or game_state.sheriff_id == player.player_id:
        parts.append(
            "\n💭 作为警长，你可以思考：\n"
            "- 如何利用归票权，引导投票方向？归票给谁最有利于你的阵营？\n"
            "- 如果死亡，警徽移交给谁？如何通过警徽传递信息？\n"
            "- 你的1.5票投票权，在什么情况下能起到决定性作用？\n"
        )
    return "".join(parts)


def build_role_pitfalls_text(player: Player) -> str:
    """
    生成角色思考维度文本（统一入口，调用各角色的方法）
    
    注意：这个函数返回的是"思考维度"版本（💭），用于 prompt 中的思考引导
    如果需要"常见误区与反例"版本（🚫），请使用 RolePromptKnowledge.build_role_pitfalls_text()
    """
    role_name = player.role.name
    
    # 调用各角色的 get_thinking_dimensions() 方法
    if role_name == "预言家":
        from .prophet_prompts import ProphetPrompts
        return ProphetPrompts.get_thinking_dimensions()
    elif role_name == "女巫":
        from .witch_prompts import WitchPrompts
        return WitchPrompts.get_thinking_dimensions()
    elif role_name == "猎人":
        from .hunter_prompts import HunterPrompts
        return HunterPrompts.get_thinking_dimensions()
    elif role_name == "狼王":
        from .wolf_king_prompts import WolfKingPrompts
        return WolfKingPrompts.get_thinking_dimensions()
    elif role_name == "狼人":
        from .werewolf_prompts import WerewolfPrompts
        return WerewolfPrompts.get_thinking_dimensions()
    elif role_name == "白痴":
        return CommonPrompts.get_idiot_thinking_dimensions()
    elif role_name == "村民":
        return CommonPrompts.get_villager_thinking_dimensions()
    
    return ""


def build_speech_style_by_order(speech_order: int) -> str:
    """根据发言顺序提供思考引导。"""
    if speech_order == 1:
        return (
            "\n💭 你是第一个发言，可以思考：\n"
            "- 你掌握的信息有限，如何表达不确定性？\n"
            "- 如何为后续玩家留下讨论空间，而不是过早下结论？\n"
        )
    if speech_order <= 3:
        return (
            "\n💭 你是前置位发言，可以思考：\n"
            "- 基于已有信息，你能提供什么新的视角？\n"
            "- 如何避免重复前置位已经说过的内容？\n"
        )
    if speech_order >= 9:
        return (
            "\n💭 你是末置位发言，可以思考：\n"
            "- 如何归纳前面的关键信息，形成可执行的结论？\n"
            "- 如何回应前面的矛盾点，而不是泛泛总结？\n"
        )
    return (
        "\n💭 你是中置位发言，可以思考：\n"
        "- 如何连接前后信息，形成完整的逻辑链？\n"
        "- 前置位遗漏了什么关键点，你可以补充？\n"
    )


class CommonPrompts:
    """通用 Prompt 构建器 - 所有角色共用"""
    
    @staticmethod
    def build_speech_prompt(player: Player, game_state: GameState, 
                           speech_order: int, current_round_speeches: List[Dict] = None) -> str:
        """
        构建发言阶段的提示词
        
        Args:
            player: 当前发言的玩家
            game_state: 游戏状态
            speech_order: 发言顺序（第几个发言）
            current_round_speeches: 当前轮次中已经发言的内容列表（用于只显示前置位发言）
        
        Returns:
            完整的提示词
        """
        # 导入角色特定的分析函数（延迟导入，避免循环导入）
        from .prophet_prompts import ProphetPrompts
        from .werewolf_prompts import WerewolfPrompts
        
        # 获取当前轮次中前置位的发言（只包含发言顺序在当前玩家之前的）
        current_round_speeches_text = ""
        if current_round_speeches:
            for speech_info in current_round_speeches:
                # 只包含发言顺序小于当前顺序的发言（前置位）
                if speech_info.get("order", 999) < speech_order:
                    current_round_speeches_text += f"{format_player_id(speech_info['player_id'])} ({speech_info['player_name']}): {speech_info['speech']}\n"
        
        # 获取历史轮次中该玩家能够接触到的所有信息
        # 包括：该轮次的所有发言（前置位+后置位）、投票结果、死亡信息等
        historical_info_text = ""
        for round_num in range(1, game_state.round_number):
            round_info = []
            
            # 1. 收集该轮次的所有发言（玩家发言后可以听到后续发言）
            # ⚠️ 重要：警上发言也是发言！必须包含在内
            round_speeches = [e for e in game_state.game_history 
                           if e.round_number == round_num and e.event_type in ["speech", "sheriff_speech"]]
            
            # 找到该玩家在该轮次的发言位置，以判断是否能听到后置位发言
            player_spoke_in_round = False
            player_speech_order = None
            for idx, event in enumerate(round_speeches):
                if event.player_id == player.player_id:
                    player_spoke_in_round = True
                    player_speech_order = idx + 1
                    break
            
            if round_speeches:
                speeches_str = ""
                # 分别处理警上发言和白天发言
                sheriff_speeches = [e for e in round_speeches if e.event_type == "sheriff_speech"]
                day_speeches = [e for e in round_speeches if e.event_type == "speech"]
                
                if sheriff_speeches:
                    speeches_str += "【警上发言】（重要！）\n"
                    for event in sheriff_speeches:
                        speaker = next((p for p in game_state.players 
                                      if p.player_id == event.player_id), None)
                        if speaker:
                            order_marker = ""
                            if event.player_id == player.player_id:
                                order_marker = " (你的发言)"
                            speeches_str += f"  - {format_player_id(event.player_id)} ({speaker.name}){order_marker}: {event.content}\n"
                
                if day_speeches:
                    if sheriff_speeches:
                        speeches_str += "\n【白天发言】\n"
                    for event in day_speeches:
                        speaker = next((p for p in game_state.players 
                                      if p.player_id == event.player_id), None)
                        if speaker:
                            order_marker = ""
                            if event.player_id == player.player_id:
                                order_marker = " (你的发言)"
                            speeches_str += f"  - {format_player_id(event.player_id)} ({speaker.name}){order_marker}: {event.content}\n"
                
                if speeches_str:
                    round_info.append(f"发言：\n{speeches_str}")
            
            # 2. 收集该轮次的投票结果（所有人都能看到）
            round_votes = {}
            for event in game_state.game_history:
                if event.round_number == round_num and event.event_type == "vote":
                    voter_id = event.player_id
                    target_id = event.content.get("target_id") if isinstance(event.content, dict) else None
                    if target_id:
                        if target_id not in round_votes:
                            round_votes[target_id] = []
                        round_votes[target_id].append(voter_id)
            
            if round_votes:
                votes_str = ""
                for target_id, voters in round_votes.items():
                    target = next((p for p in game_state.players if p.player_id == target_id), None)
                    target_name = target.name if target else format_player_id(target_id)
                    votes_str += f"  - {format_player_id(target_id)} ({target_name}): {len(voters)}票 (来自: {', '.join([format_player_id(v) for v in voters])})\n"
                
                # 找出被淘汰的玩家
                eliminated = [e for e in game_state.game_history 
                            if e.round_number == round_num and e.event_type == "death" and e.phase == "voting"]
                if eliminated:
                    for death_event in eliminated:
                        votes_str += f"  → {format_player_id(death_event.player_id)} 被投票淘汰\n"
                
                if votes_str:
                    round_info.append(f"投票结果：\n{votes_str}")
            
            # 3. 收集该轮次的死亡信息（夜晚死亡，所有人都能看到）
            night_deaths = [e for e in game_state.game_history 
                          if e.round_number == round_num and e.event_type == "death" and e.phase == "night"]
            if night_deaths:
                deaths_str = ""
                for death_event in night_deaths:
                    dead_player = next((p for p in game_state.players 
                                      if p.player_id == death_event.player_id), None)
                    if dead_player:
                        deaths_str += f"  - {format_player_id(death_event.player_id)} ({dead_player.name}) 在夜晚死亡\n"
                if deaths_str:
                    round_info.append(f"夜晚死亡：\n{deaths_str}")
            
            # 4. 特权信息（只有角色自己知道，除非在发言中公开）
            # 规则：各个角色的特权信息，如果未在白天发言阶段表达，则有且只有角色自己能知道
            # 如果角色在发言中透露了这些信息，其他玩家可以从发言中知道（见第1步的发言收集）
            # 
            # 动态部分：调用各角色的动态信息构建方法
            role_name = player.role.name
            if role_name == "预言家":
                from .prophet_prompts import ProphetPrompts
                privilege_info = ProphetPrompts.build_historical_privilege_info(player, game_state, round_num)
                round_info.extend(privilege_info)
            elif role_name == "女巫":
                from .witch_prompts import WitchPrompts
                privilege_info = WitchPrompts.build_historical_privilege_info(player, game_state, round_num)
                round_info.extend(privilege_info)
            elif player.role.team.value == "evil":
                from .werewolf_prompts import WerewolfPrompts
                privilege_info = WerewolfPrompts.build_historical_privilege_info(player, game_state, round_num)
                round_info.extend(privilege_info)
            
            # 如果该轮次有任何信息，添加到历史信息中
            if round_info:
                historical_info_text += f"\n[第{round_num}轮]\n" + "\n".join(round_info) + "\n"
        
        # 构建存活和死亡玩家信息
        alive_info = ", ".join([f"{format_player_id(p.player_id)} ({p.name})" 
                               for p in game_state.alive_players])
        dead_info = ", ".join([f"{format_player_id(p.player_id)} ({p.name})" 
                              for p in game_state.dead_players]) if game_state.dead_players else "无"
        
        # 构建夜晚信息
        # 规则：
        # 1. 如果是平安夜（有人被救），其他玩家（非女巫）不应该知道被攻击的是谁
        # 2. 只有女巫知道她救了谁
        # 3. 只有预言家知道自己的查验结果
        night_info_text = ""
        if game_state.round_number > 0 and game_state.night_actions.get("actions"):
            # 检查是否有死亡（攻击未救、被毒）
            # ⚠️ 重要：必须先收集所有 save 事件，再检查 attack，避免顺序问题导致错误判断
            saved_ids = set()
            for action in game_state.night_actions["actions"]:
                if action["action_type"] == "save":
                    saved_ids.add(action["target_id"])
            
            # 现在检查是否有攻击导致死亡
            has_deaths = False
            for action in game_state.night_actions["actions"]:
                if action["action_type"] == "attack":
                    if action["target_id"] not in saved_ids:
                        has_deaths = True
                        break
                elif action["action_type"] == "poison":
                    # 被毒死也算死亡
                    has_deaths = True
                    break
            
            # 构建夜晚信息
            night_info_parts = []
            
            # 首先处理非特权信息（所有人都能看到的信息）
            # 对于狼人攻击：只有在有人死亡的情况下，才显示攻击信息给所有玩家（非狼人）
            for action in game_state.night_actions["actions"]:
                if action["action_type"] == "attack":
                    target_id = action["target_id"]
                    # 只有在有人死亡的情况下，才显示攻击信息给所有玩家（非狼人）
                    if has_deaths and target_id not in saved_ids and player.role.team.value != "evil":
                        night_info_parts.append(f"- 狼人攻击了 {format_player_id(target_id)}，该玩家死亡。")
            
            # 然后处理特权信息（动态部分）：调用各角色的动态信息构建方法
            role_name = player.role.name
            if role_name == "预言家":
                from .prophet_prompts import ProphetPrompts
                privilege_info = ProphetPrompts.build_night_privilege_info(
                    player, game_state, game_state.night_actions["actions"]
                )
                night_info_parts.extend(privilege_info)
            elif role_name == "女巫":
                from .witch_prompts import WitchPrompts
                privilege_info = WitchPrompts.build_night_privilege_info(
                    player, game_state, game_state.night_actions["actions"], saved_ids
                )
                night_info_parts.extend(privilege_info)
            elif player.role.team.value == "evil":
                from .werewolf_prompts import WerewolfPrompts
                privilege_info = WerewolfPrompts.build_night_privilege_info(
                    player, game_state, game_state.night_actions["actions"], saved_ids, has_deaths
                )
                night_info_parts.extend(privilege_info)
            
            # 如果没有任何夜晚信息需要显示，检查是否是平安夜
            if not night_info_parts:
                # 检查是否有死亡
                if not has_deaths:
                    # 平安夜 - 非女巫、非狼人玩家不应该知道任何具体信息
                    if player.role.name != "女巫" and player.role.team.value != "evil":
                        night_info_text = "昨晚是平安夜。"
                    else:
                        # 女巫或狼人的信息已经在上面添加了，但如果为空说明女巫没有解药（不知道刀口）
                        # 对于狼人，如果没有攻击信息（不应该发生），也显示平安夜
                        night_info_text = "昨晚是平安夜。"
                else:
                    night_info_text = "昨晚的行动：\n" + "\n".join(night_info_parts)
            elif night_info_parts:
                # 检查是否有非特权信息（即所有人都能看到的信息）
                non_privilege_parts = [p for p in night_info_parts if not p.startswith("【")]
                if non_privilege_parts:
                    night_info_text = "昨晚的行动：\n" + "\n".join(night_info_parts)
                else:
                    # 只有特权信息（预言家/女巫/狼人），对于其他玩家只显示"平安夜"
                    if player.role.name == "预言家" or player.role.name == "女巫" or player.role.team.value == "evil":
                        night_info_text = "昨晚的行动：\n" + "\n".join(night_info_parts)
                    else:
                        # 非特权玩家：如果只有特权信息，且没有死亡，则只显示"平安夜"
                        if not has_deaths:
                            night_info_text = "昨晚是平安夜。"
                        else:
                            night_info_text = "昨晚的行动：\n" + "\n".join(night_info_parts)
        
        # 根据发言顺序提供思考引导
        speech_style_hint = build_speech_style_by_order(speech_order)
        
        # 预言家思考引导
        prophet_strategy_hint = ""
        if player.role.name == "预言家":
            # 检查是否之前发过查杀或金水
            previous_speeches = [e for e in game_state.game_history 
                                if e.event_type in ["sheriff_speech", "speech"] and e.player_id == player.player_id]
            has_revealed = False
            for speech_event in previous_speeches:
                content = speech_event.content if isinstance(speech_event.content, str) else ""
                if "查杀" in content or "金水" in content or "预言家" in content or "查验" in content:
                    has_revealed = True
                    break
            
            if has_revealed:
                prophet_strategy_hint = "\n💭 你之前已经公开身份/查杀，可以思考：\n- 查杀目标是否已经出局？如果出局了，是否需要报新的查验信息？\n- 当前局势下，继续公开新信息还是保持现状更有利？\n- 如何利用已有的身份优势，继续引导好人阵营？"
            else:
                prophet_strategy_hint = "\n💭 作为预言家，你可以思考：\n- 当前局势下，公开身份还是隐藏身份更有利？\n- 如果公开，如何通过查验信息建立可信度？\n- 如果隐藏，什么时候是公开的最佳时机？\n- 场上是否有疑似预言家？如果有，如何应对？"
        
        # 狼人差异化策略提示
        werewolf_strategy_hint = WerewolfPrompts.build_speech_strategy_hint(
            player, game_state, current_round_speeches, speech_order
        )
        
        # 获取本局游戏的角色配置
        role_counts = {}
        for p in game_state.players:
            role_name = p.role.name
            role_counts[role_name] = role_counts.get(role_name, 0) + 1
        role_config_text = "本局游戏角色配置："
        for role_name, count in sorted(role_counts.items()):
            role_config_text += f"\n- {role_name}：{count}人"
        
        # 使用新的层次化prompt系统
        prompt = f"""
{BasePromptRules.get_combined_base()}

{RolePromptKnowledge.get_role_knowledge(player.role.name)}

=== 本局游戏配置 ===
{len(game_state.players)}人局
{role_config_text}

=== 你的身份 ===
你是：{format_player_id(player.player_id)}
角色：{player.role.name}
阵营：{"好人阵营" if player.role.team.value == "good" else "狼人阵营"}
阵营目标：{"淘汰所有狼人" if player.role.team.value == "good" else "狼人数量 >= 好人数量"}
角色能力：{player.role.description}

💭 发言时，请明确说明你是{format_player_id(player.player_id)}，不要说自己是其他号码的玩家。

{"\n💭 **你是警长，可以思考**：\n" + (
    "- 如何利用归票权，引导投票方向？归票给谁最有利于你的阵营？\n"
    "- 如果死亡，警徽移交给谁？如何通过警徽传递信息？\n"
    "- 你的1.5票投票权，在什么情况下能起到决定性作用？\n"
) if player.is_sheriff else ""}
{prophet_strategy_hint}{werewolf_strategy_hint}{build_role_strategy_text(player, game_state)}

{PromptAnalyzer.build_context_info(game_state, player, speech_order)}

存活玩家（{len(game_state.alive_players)}人）：{alive_info}
已死亡玩家：{dead_info}

💭 **关于你的存活状态**：
- 你正在发言，说明你还活着
- 思考：你掌握哪些信息？哪些信息是你应该知道的？哪些信息是你不应该知道的？

=== 夜晚信息 ===
{night_info_text if night_info_text else "暂无夜晚信息"}

💭 **关于平安夜的思考**：
- 如果夜晚信息显示"昨晚是平安夜"，这意味着：无人死亡（可能是女巫救人，也可能是狼人空刀）
- 思考：作为普通玩家，你能知道什么？不能知道什么？
- 思考：只有哪些角色能知道平安夜的具体刀口？如果你不是这些角色，如何避免在发言中泄露不应该知道的信息？

=== 本轮前置位玩家的发言 ===
{current_round_speeches_text if current_round_speeches_text else "还没有其他玩家发言（你是第一个发言的）"}

=== ⚠️ 警上发言回顾（重要！）===
{chr(10).join([
    f"【警上】{format_player_id(e.player_id)}: {e.content[:150]}..." 
    for e in game_state.game_history 
    if e.event_type == "sheriff_speech" and e.round_number == game_state.round_number
]) if any(e.event_type == "sheriff_speech" and e.round_number == game_state.round_number for e in game_state.game_history) else "本轮暂无警上发言"}

💭 **关于警上发言的思考**：
- 警上发言也是发言，如果有人在上警时跳了身份或发了查杀/金水，这些信息在白天仍然有效
- 思考：如何利用警上发言的信息，形成完整的逻辑链？

=== 预言家情况分析（关键！）===
{ProphetPrompts.build_prophet_analysis(game_state, player, speech_order, current_round_speeches)}

=== 历史轮次信息（你能接触到的所有信息） ===
{historical_info_text if historical_info_text else "暂无历史信息"}

=== 你的发言历史 ===
{chr(10).join([f"第{i+1}轮: {speech}" for i, speech in enumerate(player.speeches[-3:])]) if player.speeches else "暂无发言历史"}

=== 发言风格思考 ===
💭 思考如何让发言更自然、更像真人玩家：
- 使用口语化表达，如"我有点懵"、"X号我认不下"等
- 避免模板化开场，直接切入观点
- 可以有一些不确定、困惑的情绪
- 逻辑可以有跳跃，不需要完美
- 如果你是狼人，思考如何与其他狼人队友形成差异

{speech_style_hint}

=== 发言内容思考 ===
💭 你可以思考：
- 基于你当前掌握的信息，你能得出什么结论？
- 如何针对其他玩家的发言表达观点？
- 如何保持符合你的角色身份？

💭 **关于逻辑的思考**：
- 发言顺序是固定的，玩家必须按照顺序等待，不能提前发言
- 思考：如果要质疑跳身份的时机，应该质疑什么？是战术动机还是行为逻辑？
- 理解发言顺序：前置位玩家（已经发言的）你可以听到，后置位玩家（还没发言的）你听不到

💭 **战术灵活性思考**：
- 没有固定的发言模板，可以根据局势灵活调整策略
- 思考：当前局势下，主动带节奏还是保守观察更有利？
- 思考：你的发言位置、场上信息、其他玩家的发言，如何影响你的策略选择？

💭 **关于重复观点的思考**：
- 如果你同意前置位的观点，如何简单提及后提出自己独特的视角？
- 思考：如何从不同角度分析问题（位置、时间线、行为模式等）？
- 思考：如何形成独特的发言风格和关注重点？

💭 **关于发言长度**：
- 思考：如何在100字以内，简洁有力地表达你的观点？

请直接输出你的发言内容，用自然的口语化方式表达，直接开始："""

        return prompt
    
    @staticmethod
    def build_vote_prompt(player: Player, game_state: GameState) -> str:
        """
        构建投票阶段的提示词
        
        Args:
            player: 投票的玩家
            game_state: 游戏状态
        
        Returns:
            完整的提示词
        """
        # 获取本轮的发言
        round_speeches = [event for event in game_state.game_history 
                         if event.round_number == game_state.round_number 
                         and event.event_type == "speech"]
        
        speeches_text = ""
        for event in round_speeches:
            speaker = next((p for p in game_state.players if p.player_id == event.player_id), None)
            if speaker:
                speeches_text += f"{format_player_id(event.player_id)} ({speaker.name}): {event.content}\n"
        
        # 检查是否有警长，并提取警长的归票目标
        sheriff_nomination = None
        sheriff_id = None
        if game_state.sheriff_id:
            sheriff = next((p for p in game_state.players 
                          if p.player_id == game_state.sheriff_id and p.alive), None)
            if sheriff:
                sheriff_id = sheriff.player_id
                # 查找警长在本轮的发言
                sheriff_speech = None
                for event in round_speeches:
                    if event.player_id == sheriff_id:
                        sheriff_speech = event.content
                        break
                
                # 从警长发言中提取归票目标
                if sheriff_speech:
                    import re
                    # 匹配"归票X号"、"我归票X号"、"归票X号玩家"等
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
        
        # 构建警长归票信息
        sheriff_info = ""
        if sheriff_nomination:
            sheriff_info = f"\n⚠️⚠️⚠️ **【重要】警长归票信息** ⚠️⚠️⚠️：\n"
            sheriff_info += f"- 警长 {format_player_id(sheriff_id)} 在发言中明确归票：**{format_player_id(sheriff_nomination)}**\n"
            if player.player_id == sheriff_id:
                sheriff_info += f"- **你是警长！你必须投票给你归票的目标（{format_player_id(sheriff_nomination)}），否则会自相矛盾！**\n"
                sheriff_info += f"- ⚠️ 重要：你在发言中说\"我归票{format_player_id(sheriff_nomination)}\"，投票时必须投票给{format_player_id(sheriff_nomination)}，不能投给别人！\n"
            else:
                sheriff_info += f"- **作为其他玩家，你通常应该跟警长的归票**\n"
                sheriff_info += f"- **如果你不跟警长归票，必须有非常充分的理由**，否则会被质疑（因为警长有1.5票，且归票通常是经过深思熟虑的）\n"
                sheriff_info += f"- **不跟归票的合理理由**可能包括：\n"
                sheriff_info += f"  * 你有明确的证据证明警长归票目标是好人（如你是预言家，知道归票目标是金水）\n"
                sheriff_info += f"  * 你有更可疑的目标（但必须有充分理由）\n"
                sheriff_info += f"  * 你怀疑警长本身是狼人（需要明确说明理由）\n"
                sheriff_info += f"- **⚠️ 警告**：如果你投票给其他目标而不是{format_player_id(sheriff_nomination)}，必须在reason中详细说明为什么，否则你的投票会被视为可疑行为\n"
        
        prompt = f"""现在是投票阶段，你需要投票淘汰一名玩家。

=== 当前状态 ===
轮次：第 {game_state.round_number} 轮
存活玩家：{", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in game_state.alive_players if p.player_id != player.player_id])}
{sheriff_info if sheriff_info else ""}
=== 本轮发言摘要 ===
{speeches_text if speeches_text else "暂无发言"}

=== 你的角色 ===
{player.role.name}（{"好人阵营" if player.role.team.value == "good" else "狼人阵营"}）
{"\n⚠️ **你是警长**：你拥有1.5票投票权，你的投票将算作1.5票。" if player.is_sheriff else ""}

💡 投票战术灵活性：
投票是决定性的行动，可以根据局势灵活选择：

**投票策略：**
- **跟查杀**：如果预言家发了查杀，可以跟票
- **跟警长归票**：如果有警长且警长明确归票，通常应该跟票（除非有充分理由不跟）
- **投可疑玩家**：如果发言逻辑有问题，可以投他
- **投边缘玩家**：如果场上没有明显目标，可以投发言少的
- **战术性投票**：可以根据轮次、场上局势灵活调整
- **分票策略**：如果有多个可疑目标，可以分票或集中票

**角色考虑：**
- **预言家**：通常要号票出查杀，但也可以根据局势调整
- **女巫**：可以根据银水信息和场上局势投票
- **猎人**：可以有自己的判断，不一定完全跟预言家
- **村民**：可以根据逻辑分析投票
- **狼人**：可以根据团队策略投票（倒钩、冲锋等）

{"⚠️⚠️⚠️ **【警长必须遵守的规则】** ⚠️⚠️⚠️：\n" if player.is_sheriff and sheriff_nomination else ""}
{"- **你在发言中明确归票了 " + format_player_id(sheriff_nomination) + "，投票时必须投票给 " + format_player_id(sheriff_nomination) + "**\n" if player.is_sheriff and sheriff_nomination else ""}
{"- **不能投票给其他目标**，否则会自相矛盾，暴露你的真实意图或逻辑错误\n" if player.is_sheriff and sheriff_nomination else ""}
{"- 如果你的归票目标是" + format_player_id(sheriff_nomination) + "，投票时也必须投" + format_player_id(sheriff_nomination) + "\n" if player.is_sheriff and sheriff_nomination else ""}

请基于游戏局势、所有玩家的发言和你的角色身份，灵活选择投票目标。
请以JSON格式返回：{{"target_id": <玩家编号>, "reason": "<投票理由>"}}"""
        
        return prompt
    
    @staticmethod
    def build_last_words_prompt(player: Player, game_state: GameState) -> str:
        """
        构建遗言的提示词
        
        Args:
            player: 死亡的玩家
            game_state: 游戏状态
        
        Returns:
            完整的提示词
        """
        prompt = f"""你刚刚在首夜死亡了，现在你有机会发表遗言。

=== 你的身份 ===
角色：{player.role.name}
阵营：{"好人阵营" if player.role.team.value == "good" else "狼人阵营"}

=== 当前存活玩家 ===
{", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in game_state.alive_players])}

=== 死亡情况 ===
{player.role.name} {format_player_id(player.player_id)} ({player.name}) 在首夜死亡

作为{player.role.name}，你可以：
1. 说明你的身份（或隐藏身份，取决于你的策略）
2. 表达你对游戏的看法和怀疑
3. 给其他玩家一些建议
4. 如果是好人，帮助好人阵营找出狼人
5. 如果是狼人，可以尝试混淆视听

请发表一段遗言（**严格控制100字以内**，简洁有力），直接输出内容，不要包含"我的遗言是"等前缀："""
        return prompt
    
    @staticmethod
    def get_idiot_thinking_guide() -> str:
        """获取白痴思考引导模板（用于 prompt 中的思考引导）"""
        return (
            "\n💭 作为白痴，你可以思考：\n"
            "- 如何通过发言和投票，帮助好人阵营推进游戏？\n"
            "- 如果被投票出局，翻牌前如何留下最有价值的信息？\n"
            "- 失去投票权后，如何通过发言继续影响局势？\n"
        )
    
    @staticmethod
    def get_idiot_thinking_dimensions() -> str:
        """获取白痴思考维度模板"""
        return (
            "\n💭 思考维度：\n"
            "- 如何通过正常的发言和投票，帮助好人阵营？\n"
            "- 如果被投票出局，如何留下最有价值的信息？\n"
        )
    
    @staticmethod
    def get_villager_thinking_guide() -> str:
        """获取村民思考引导模板（用于 prompt 中的思考引导）"""
        return (
            "\n💭 作为村民，你可以思考：\n"
            "- 如何从发言、票型、时间线中找出逻辑线索？\n"
            "- 如何区分可信的信息源和可疑的发言？\n"
            "- 你的发言位置，如何最大化信息价值？\n"
        )
    
    @staticmethod
    def get_villager_thinking_dimensions() -> str:
        """获取村民思考维度模板"""
        return (
            "\n💭 思考维度：\n"
            "- 如何从时间线、互验链、票型中找出逻辑线索？\n"
            "- 如何避免重复他人观点，提供独特的分析视角？\n"
        )
    
    @staticmethod
    def get_idiot_basic_strategy() -> str:
        """获取白痴基础/进阶策略模板"""
        return (
            "\n💡 白痴基础玩法：\n"
            "- 被公投淘汰时翻牌存活，但失去发言与投票权\n"
            "- 平时尽量不成为推土机焦点\n"
            "\n🔧 进阶思路：\n"
            "- 以好人视角稳推进，避免为了显白而做夸张演技\n"
            "- 临翻前留好票流与视角清单，帮助队友后续推进\n"
        )
    
    @staticmethod
    def get_idiot_pitfalls() -> str:
        """获取白痴常见误区与反例"""
        return (
            "\n🚫 白痴常见误区与反例：\n"
            "- 误区：为了显白过度演技 → 反例：'用正常好人视角推进，不强行作秀'\n"
            "- 误区：翻前不留信息 → 反例：'翻前给出票流建议和优先序'\n"
        )
    
    @staticmethod
    def get_villager_basic_strategy() -> str:
        """获取村民基础/进阶策略模板"""
        return (
            "\n💡 村民基础玩法：\n"
            "- 以发言与票型贡献价值，避免空洞情绪\n"
            "- 跟随可信的信息源与结构化推理\n"
            "\n🔧 进阶思路：\n"
            "- 关注时间线、互验链与自洽性，构建可执行票流\n"
            "- 前置位给框架，后置位做归纳，减少重复信息\n"
        )
    
    @staticmethod
    def get_villager_pitfalls() -> str:
        """获取村民常见误区与反例"""
        return (
            "\n🚫 村民常见误区与反例：\n"
            "- 误区：只给态度不讲结构 → 反例：'基于时间线和互验链给出可执行票流'\n"
            "- 误区：重复他人内容 → 反例：'承接A的观点，补充新的维度：站位/票型…'\n"
        )
    
    @staticmethod
    def get_idiot_advanced_strategy(player: Player, game_state: GameState) -> str:
        """获取白痴深度策略（v2.0 框架）"""
        revealed = player.idiot_revealed
        status = "已翻牌（失去投票权但保留发言权）" if revealed else "未翻牌"
        
        return f"""
## 🃏 白痴深度策略

### 当前状态
{status}

### 思维深度

**战术价值**：
- **免死特性**：可以为好人测试狼人（挑衅让狼推你）
- **信息价值**：翻牌时机能传递重要信息
- **投票权价值**：翻牌后失去投票权，要在翻牌前发挥价值

**何时翻牌收益最大**：
- 关键轮次被推（比如平票局面，你翻牌能多一轮）
- 狼人主推你时翻牌（暴露狼人意图）
- 后期轮次紧张时（多一天可能改变局势）

**身份运用**：
- **挑衅测试**：故意表现激进，看谁想推你
- **抗推位价值**：相当于多一条命，可以更大胆发言
- **翻牌后价值**：虽失去投票权，但发言权仍在，继续分析

### 语言技巧

**挑衅测试**（未翻牌时）：
```
"你们想推我就推吧，看看会发生什么"
"我敢这么说话，是因为我不怕被推"
```

**翻牌宣言**：
```
"我是白痴，翻牌不死。
现在好人少了一个抗推位，狼队压力更大了。
我建议大家重点关注刚才谁在使劲推我。"
```

**翻牌后分析引导**：
```
"虽然我不能投票，但我建议好人重点关注A和B的票型"
"从X号推我的发言来看，他很可能是狼"
"我会继续用我的分析帮助好人"
```

### 关键决策点

**是否提前暴露身份**：
- ❌ 通常不提前：保持威慑（狼人不知道你是白痴）
- ✅ 特殊情况：被强推时可以提前说，避免好人票你

**如何利用免死**：
- 更激进的发言（反正不怕被推）
- 挑衅可疑玩家（观察谁想推你）
- 作为测试工具（让狼人浪费推人机会）

**翻牌后的作用**：
- 继续发言分析（发言权还在）
- 指出票型问题（你的观察视角独特）
- 提醒好人注意（谁在推你时最卖力）
"""
    
    @staticmethod
    def get_villager_advanced_strategy(player: Player, game_state: GameState) -> str:
        """获取平民深度策略（v2.0 框架）"""
        return """
## 👥 平民深度策略

### 思维深度

**信息甄别能力**：
- **真假预言家**：对比逻辑、查验合理性、团队构成
- **发言分析**：谁的逻辑清晰？谁的行为符合身份？
- **投票记录**：谁的票总是和好人一致？谁总是关键时刻投错？

**行为模式识别**：
- **好人行为**：逻辑清晰、立场明确、行为一致
- **狼人行为**：逻辑矛盾、推卸责任、关键时刻倒戈
- **中立行为**：墙头草、骑墙、不表态（可能是深水狼）

**投票影响力**：
- **你的每一票都至关重要**
- **不要被狼人利用**：避免盲目跟风
- **关键时刻站队**：必须做出选择，不能弃权

### 语言技巧

**理性分析模板**：
```
"我从三个角度分析这个局面：

1. **逻辑角度**：预言家的验人是否合理？
2. **行为角度**：每个人的行为是否符合身份？
3. **团队角度**：两边的团队谁更干净？

基于以上分析，我的判断是..."
```

**质疑技巧**：
```
"你能解释一下为什么你从A观点跳到B观点吗？"
"你说你相信预言家，为什么又投他的金水？"
"你的这个行为和你声称的身份不匹配"
```

**站边理由**：
```
"我站边X玩家，原因有三：
1. 他的逻辑链更完整
2. 他的团队看起来更干净
3. 对方团队有Y和Z两个明显可疑的人"
```

### 关键决策点

**如何站边**：
- 不要盲目：基于逻辑和信息
- 不要摇摆：频繁改变立场会被怀疑
- 敢于调整：有新信息时可以改变，但要说明理由

**如何发挥价值**：
- **逻辑推理**：用推理帮助好人识别狼人
- **信息整合**：整理场上信息，提供视角
- **关键投票**：在票型焦灼时投出关键一票

**如何避免被误认为狼**：
- 逻辑自洽：发言和投票一致
- 态度坚定：不要过于保留或模糊
- 行为符合身份：平民就应该有平民的样子（积极推理、帮助好人）

**何时可以激进**：
- 为神职探路（试探可疑玩家）
- 打破僵局（主动质疑，推动进程）
- 关键时刻（用自己的确定性引导好人）

### 平民的价值

不要小看平民的作用：
- ✅ 平民是好人的基本盘
- ✅ 清晰的逻辑能带动好人
- ✅ 关键时刻的坚定能逆转局势
- ✅ 平民可以更激进（用自己换信息）
"""


def get_role_strategy(player: Player, game_state: GameState) -> str:
    """
    根据角色获取深度策略（v2.0 框架）
    
    这个函数统一调用各个角色 prompt 类中的 get_advanced_strategy 方法
    
    Args:
        player: 玩家对象
        game_state: 游戏状态
    
    Returns:
        角色策略文本
    """
    role_name = player.role.name
    
    # 导入各个角色的 prompt 类（延迟导入避免循环依赖）
    if role_name == "预言家":
        from .prophet_prompts import ProphetPrompts
        return ProphetPrompts.get_advanced_strategy(player, game_state)
    elif role_name == "女巫":
        from .witch_prompts import WitchPrompts
        return WitchPrompts.get_advanced_strategy(player, game_state)
    elif role_name == "狼王":
        from .wolf_king_prompts import WolfKingPrompts
        return WolfKingPrompts.get_advanced_strategy(player, game_state)
    elif role_name == "猎人":
        from .hunter_prompts import HunterPrompts
        return HunterPrompts.get_advanced_strategy(player, game_state)
    elif role_name == "白痴":
        return CommonPrompts.get_idiot_advanced_strategy(player, game_state)
    elif role_name == "村民":
        return CommonPrompts.get_villager_advanced_strategy(player, game_state)
    elif role_name == "狼人":
        from .werewolf_prompts import WerewolfPrompts
        return WerewolfPrompts.get_advanced_strategy(player, game_state)
    else:
        return f"## {role_name}策略\n\n暂无专门策略，请参考通用策略框架。"

