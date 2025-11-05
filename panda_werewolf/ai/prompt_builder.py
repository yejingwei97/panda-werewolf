"""
提示词构建器
"""
from typing import List, Dict, Any, Optional
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState


def format_player_id(player_id: int) -> str:
    """格式化玩家ID为显示名称"""
    return f"{player_id}号玩家"


# 角色基础/进阶策略模板（口语化，供提示词注入）
ROLE_STRATEGY_TEMPLATES: Dict[str, str] = {
    "预言家": (
        "\n💡 预言家基础玩法：\n"
        "- 夜晚查验，白天基于查验信息带队\n"
        "- 有明确查杀时，适时跳身份带节奏；验到好人可报金水稳阵脚\n"
        "\n🔧 进阶思路：\n"
        "- 根据发言顺序与存活风险决定跳不跳：前置位可适度保守，后置位更容易完整表达\n"
        "- 被刀风险高时可暂时隐身，观察场上再跳；遇到对跳要给出清晰时间线与票型依据\n"
        "- 发查杀要可执行：明确当轮推进对象与备选方案\n"
    ),
    "女巫": (
        "\n💡 女巫基础玩法：\n"
        "- 一瓶解药一瓶毒药，一晚只能用一瓶\n"
        "- 解药优先救强神与关键身位，毒药用于解决深水或关键狼人\n"
        "\n🔧 进阶思路：\n"
        "- 若预感自己会被刀，可考虑解药留存，但需权衡胜负线\n"
        "- 平安夜刀口信息不要轻易外露；必要时通过话术暗示而非直给\n"
        "- 毒前先过白天票型与信息闭环，避免误毒强神\n"
    ),
    "猎人": (
        "\n💡 猎人基础玩法：\n"
        "- 死亡可开枪（被女巫毒死不可开枪）\n"
        "- 平时稳住身份，避免被误投\n"
        "\n🔧 进阶思路：\n"
        "- 站位与视角要自然，避免暴露“带枪语气”\n"
        "- 临死前的信息价值最大：若被公投上升，提前给出枪口备选与理由\n"
        "- 枪口以团队胜率为先，不做情绪枪\n"
    ),
    "白痴": (
        "\n💡 白痴基础玩法：\n"
        "- 被公投淘汰时翻牌存活，但失去发言与投票权\n"
        "- 平时尽量不成为推土机焦点\n"
        "\n🔧 进阶思路：\n"
        "- 以好人视角稳推进，避免为了显白而做夸张演技\n"
        "- 临翻前留好票流与视角清单，帮助队友后续推进\n"
    ),
    "村民": (
        "\n💡 村民基础玩法：\n"
        "- 以发言与票型贡献价值，避免空洞情绪\n"
        "- 跟随可信的信息源与结构化推理\n"
        "\n🔧 进阶思路：\n"
        "- 关注时间线、互验链与自洽性，构建可执行票流\n"
        "- 前置位给框架，后置位做归纳，减少重复信息\n"
    ),
    "狼人": (
        "\n💡 狼人基础玩法：\n"
        "- 夜晚协同讨论与投票，白天隐藏阵营\n"
        "- 常见风格：倒钩、冲锋、划水、搅混水，队内差异化配合\n"
        "\n🔧 进阶思路：\n"
        "- 刀口与发言分离，避免信息泄露；必要时用战术话术包装\n"
        "- 利用票型制造伪共识或拆穿假共识\n"
        "- 关键夜晚围绕胜负线做“最短路径”选择，不贪心\n"
    ),
}


def build_role_strategy_text(player: Player, game_state: GameState) -> str:
    """生成角色与警长的基础/进阶策略文本。"""
    role_name = player.role.name
    parts: List[str] = []
    if role_name in ROLE_STRATEGY_TEMPLATES:
        parts.append(ROLE_STRATEGY_TEMPLATES[role_name])
    # 警长附加策略
    if getattr(player, "is_sheriff", False) or game_state.sheriff_id == player.player_id:
        parts.append(
            "\n⭐ 警长职责与进阶：\n"
            "- 基本：归票、报警徽流、合理使用1.5票、必要时移交警徽\n"
            "- 进阶：\n"
            "  * 归票要可执行：给出主票与备选，并说明放逐/保全的胜负线逻辑\n"
            "  * 报警徽流时明确优先级与原因，避免空泛指令\n"
            "  * 若你阵亡，提前声明警徽去向与下一天发言队列\n"
        )
    return "".join(parts)


# 角色常见误区与反例模板
ROLE_PITFALLS_TEMPLATES: Dict[str, str] = {
    "预言家": (
        "\n🚫 预言家常见误区与反例：\n"
        "- 误区：有查杀却迟迟不报 → 反例：‘我今晚有明确查杀，白天直接报并推进票流’\n"
        "- 误区：只报结论不报依据 → 反例：‘我查杀11号，依据是昨天票型+他的站位’\n"
    ),
    "女巫": (
        "\n🚫 女巫常见误区与反例：\n"
        "- 误区：无依据乱毒 → 反例：‘昨晚不毒，等白天票型闭环再决定’\n"
        "- 误区：平安夜显性外露刀口 → 反例：‘仅提示平安夜，不直给具体刀口信息’\n"
    ),
    "猎人": (
        "\n🚫 猎人常见误区与反例：\n"
        "- 误区：情绪枪 → 反例：‘带走逻辑最像狼的人，理由是…’\n"
        "- 误区：白天以枪压人暴露过度 → 反例：‘稳态发言，不靠枪权建立身份’\n"
    ),
    "白痴": (
        "\n🚫 白痴常见误区与反例：\n"
        "- 误区：为了显白过度演技 → 反例：‘用正常好人视角推进，不强行作秀’\n"
        "- 误区：翻前不留信息 → 反例：‘翻前给出票流建议和优先序’\n"
    ),
    "村民": (
        "\n🚫 村民常见误区与反例：\n"
        "- 误区：只给态度不讲结构 → 反例：‘基于时间线和互验链给出可执行票流’\n"
        "- 误区：重复他人内容 → 反例：‘承接A的观点，补充新的维度：站位/票型…’\n"
    ),
    "狼人": (
        "\n🚫 狼人常见误区与反例：\n"
        "- 误区：平安夜泄露刀口 → 反例：‘只说平安夜，不提具体被刀人’\n"
        "- 误区：队内发言同质化 → 反例：‘与队友风格差异化：我走倒钩/他走冲锋’\n"
    ),
}


def build_role_pitfalls_text(player: Player) -> str:
    """生成角色常见误区与反例文本。"""
    return ROLE_PITFALLS_TEMPLATES.get(player.role.name, "")


def build_speech_style_by_order(speech_order: int) -> str:
    """根据发言顺序动态调整风格与长度要求。"""
    if speech_order == 1:
        return (
            "\n🎙️ 发言顺序提示（首置位）：\n"
            "- 信息最少，保守建模：‘可能/大概/倾向于’\n"
            "- 不给过硬结论，多留讨论空间\n"
            "- 长度 180-240 字，口语化、直给观点\n"
        )
    if speech_order <= 3:
        return (
            "\n🎙️ 发言顺序提示（前置位）：\n"
            "- 基于已有信息给轻度判断\n"
            "- 避免大段复述，突出新增视角\n"
            "- 长度 200-260 字\n"
        )
    if speech_order >= 9:
        return (
            "\n🎙️ 发言顺序提示（末置位）：\n"
            "- 做归纳与收束，给可执行票流\n"
            "- 回应关键矛盾点，避免泛泛总结\n"
            "- 长度 240-320 字，直达执行\n"
        )
    return (
        "\n🎙️ 发言顺序提示（中置位）：\n"
        "- 连接前后信息，不抢结论\n"
        "- 补充关键遗漏点\n"
        "- 长度 200-280 字\n"
    )


class PromptBuilder:
    """提示词构建器"""
    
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
            round_speeches = [e for e in game_state.game_history 
                           if e.round_number == round_num and e.event_type == "speech"]
            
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
                for event in round_speeches:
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
            
            # 4.1 预言家查验结果（只有预言家自己知道）
            if player.role.name == "预言家":
                seer_checks = [e for e in game_state.game_history 
                             if e.round_number == round_num and 
                             e.event_type == "night_action" and
                             isinstance(e.content, dict) and
                             e.content.get("action_type") == "check" and
                             e.content.get("player_id") == player.player_id]
                for check_event in seer_checks:
                    target_id = check_event.content.get("target_id")
                    result = check_event.content.get("result")
                    if target_id and result:
                        target = next((p for p in game_state.players if p.player_id == target_id), None)
                        target_name = target.name if target else format_player_id(target_id)
                        round_info.append(f"【预言家特权】你的查验：{format_player_id(target_id)} ({target_name}) 的身份是 {result}")
            
            # 4.2 女巫使用药水的信息（只有女巫自己知道）
            if player.role.name == "女巫":
                witch_actions = [e for e in game_state.game_history 
                               if e.round_number == round_num and 
                               e.event_type == "night_action" and
                               isinstance(e.content, dict) and
                               e.content.get("action_type") in ["save", "poison"] and
                               e.player_id == player.player_id]
                for action_event in witch_actions:
                    action_type = action_event.content.get("action_type")
                    target_id = action_event.content.get("target_id")
                    if target_id:
                        target = next((p for p in game_state.players if p.player_id == target_id), None)
                        target_name = target.name if target else format_player_id(target_id)
                        if action_type == "save":
                            if target_id == player.player_id:
                                round_info.append(f"【女巫特权】你知道昨晚你自己被狼人攻击，你使用解药救了自己")
                            else:
                                round_info.append(f"【女巫特权】你知道昨晚 {format_player_id(target_id)} ({target_name}) 被狼人攻击，你使用解药救了他")
                        elif action_type == "poison":
                            round_info.append(f"【女巫特权】你使用毒药毒了 {format_player_id(target_id)} ({target_name})")
            
            # 4.3 狼人特权信息（只有狼人自己知道）
            if player.role.team.value == "evil":
                # 4.3.1 狼人队友信息
                werewolf_teammates = [p for p in game_state.players 
                                    if p.role.team.value == "evil" and 
                                    p.player_id != player.player_id and
                                    p.alive]
                if werewolf_teammates:
                    teammates_str = ", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in werewolf_teammates])
                    round_info.append(f"【狼人特权】你的狼人队友：{teammates_str}")
                else:
                    # 即使队友都死了，也要提醒玩家知道曾经有队友
                    dead_teammates = [p for p in game_state.players 
                                     if p.role.team.value == "evil" and 
                                     p.player_id != player.player_id and
                                     not p.alive]
                    if dead_teammates:
                        teammates_str = ", ".join([f"{format_player_id(p.player_id)} ({p.name}) - 已死亡" for p in dead_teammates])
                        round_info.append(f"【狼人特权】你的狼人队友（已死亡）：{teammates_str}")
                
                # 4.3.2 狼人攻击信息（狼人知道所有历史攻击目标）
                werewolf_attacks = [e for e in game_state.game_history 
                                  if e.round_number == round_num and 
                                  e.event_type == "night_action" and
                                  isinstance(e.content, dict) and
                                  e.content.get("action_type") == "attack"]
                if werewolf_attacks:
                    for attack_event in werewolf_attacks:
                        target_id = attack_event.content.get("target_id")
                        if target_id:
                            # 检查该目标是否被救了（通过检查是否有save事件）
                            was_saved = any(
                                e.event_type == "night_action" and
                                isinstance(e.content, dict) and
                                e.content.get("action_type") == "save" and
                                e.content.get("target_id") == target_id and
                                e.round_number == round_num
                                for e in game_state.game_history
                            )
                            target = next((p for p in game_state.players if p.player_id == target_id), None)
                            target_name = target.name if target else format_player_id(target_id)
                            if was_saved:
                                round_info.append(f"【狼人特权】你们那一晚攻击了 {format_player_id(target_id)} ({target_name})，但被女巫使用解药救了（平安夜）。")
                            else:
                                round_info.append(f"【狼人特权】你们那一晚攻击了 {format_player_id(target_id)} ({target_name})，该玩家死亡。")
            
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
            
            # 对于狼人攻击：
            # - 如果有人死亡，所有人都知道谁被攻击了（因为看到死亡）
            # - 如果是平安夜（被救），只有女巫和狼人知道被攻击的是谁
            # - 游戏规则：玩家不应该知道自己被攻击了（除非是女巫自己救自己），因为攻击发生在夜晚，玩家不知道
            for action in game_state.night_actions["actions"]:
                if action["action_type"] == "attack":
                    target_id = action["target_id"]
                    # 检查是否是当前玩家自己被攻击
                    is_self_attacked = target_id == player.player_id
                    
                    # 游戏规则：玩家不应该知道自己被攻击了，即使被救了
                    # 只有女巫救自己时，女巫才知道自己被攻击了
                    # 对于其他玩家，即使自己被攻击但被救了，也不应该知道
                    
                    # 狼人特权：狼人知道所有攻击信息（包括被救的情况）
                    if player.role.team.value == "evil":
                        if target_id in saved_ids:
                            night_info_parts.append(f"- 【狼人特权】你们昨晚攻击了 {format_player_id(target_id)}，但被女巫使用解药救了（平安夜）。")
                        else:
                            night_info_parts.append(f"- 【狼人特权】你们昨晚攻击了 {format_player_id(target_id)}，该玩家死亡。")
                    # 只有在有人死亡的情况下，才显示攻击信息给所有玩家（非狼人）
                    elif has_deaths and target_id not in saved_ids:
                        night_info_parts.append(f"- 狼人攻击了 {format_player_id(target_id)}，该玩家死亡。")
                    # 如果是平安夜（被救），只有女巫知道被攻击的是谁
                    elif player.role.name == "女巫":
                        # 游戏规则：女巫只有在还有解药的情况下，才能知道夜晚的刀口信息
                        # 检查女巫在那一轮开始时是否还有解药：
                        # 1. 如果女巫在那一轮使用了解药救人，说明她在那一轮开始时还有解药（能知道刀口）
                        # 2. 如果女巫没有使用解药，检查她现在是否还有解药；如果有，说明她在那一轮开始时也有解药
                        saved_by_witch = target_id in saved_ids and any(
                            action.get("player_id") == player.player_id 
                            for action in game_state.night_actions.get("actions", [])
                            if action.get("action_type") == "save" and action.get("target_id") == target_id
                        )
                        # 女巫在那一轮还有解药的条件：要么救人了（说明之前有解药），要么现在还有解药（说明那一轮开始时也有解药）
                        had_antidote_in_that_round = saved_by_witch or player.has_antidote
                        
                        if had_antidote_in_that_round:
                            if target_id == player.player_id:
                                night_info_parts.append(f"- 【女巫特权】你知道昨晚你自己被狼人攻击，你使用解药救了自己。")
                            elif saved_by_witch:
                                night_info_parts.append(f"- 【女巫特权】你知道昨晚 {format_player_id(target_id)} 被狼人攻击，你使用解药救了他。")
                            else:
                                # 女巫还有解药，但没有救，说明她知道了攻击目标但没有选择救
                                night_info_parts.append(f"- 【女巫特权】你知道昨晚 {format_player_id(target_id)} 被狼人攻击（但你选择不救）。")
                        # 如果女巫在那一轮开始时没有解药，不显示刀口信息
                
                elif action["action_type"] == "check":
                    # 只有预言家自己知道查验结果（特权信息）
                    if action["player_id"] == player.player_id:
                        target = next((p for p in game_state.players 
                                      if p.player_id == action["target_id"]), None)
                        if target:
                            night_info_parts.append(f"- 【预言家特权】你昨晚查验了 {format_player_id(action['target_id'])}，身份是：{target.role.name}")
            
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
        
        # 根据发言顺序调整提示
        speech_style_hint = ""
        if speech_order == 1:
            # 首置位：信息最少，应该更保守
            speech_style_hint = "\n⚠️ 你是第一个发言，信息最少。你的发言应该：\n- 提出可能性而非下定论\n- 表达不确定性和猜测\n- 不要构建过于完整的逻辑体系\n- 给后续玩家留下讨论空间"
        elif speech_order <= 3:
            speech_style_hint = "\n⚠️ 你是前置位发言，信息有限。发言应该基于已有信息，但不要过度推理。"
        
        # 预言家战术灵活性提示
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
                prophet_strategy_hint = "\n💡 预言家战术提示：你之前已经公开身份/查杀，可以考虑：\n- 继续跟进查杀目标（如果还有查杀）\n- 但也可以根据局势灵活调整，比如如果查杀目标已经出局，可以报新的查验信息\n- 或者根据场上局势选择是否继续公开新信息"
            else:
                prophet_strategy_hint = "\n💡 预言家战术提示：你可以有多种策略选择：\n- **主动跳预**：如果有查杀，可以跳出来带队\n- **隐藏身份**：如果局势不明或担心被刀，可以暂时隐藏，选择合适时机再跳\n- **报金水**：如果验到好人，可以选择报金水建立好人阵营\n- **战术性隐藏**：如果场上已经有疑似预言家，可以观察后再决定是否对跳\n- **根据局势灵活调整**：没有固定的最佳策略，要根据当前游戏状态、发言顺序、已有信息等综合判断"
        
        # 狼人差异化策略提示
        werewolf_strategy_hint = ""
        if player.role.team.value == "evil":
            # 根据player_id的模运算分配不同策略风格
            strategy_type = player.player_id % 4
            if strategy_type == 0:
                werewolf_strategy_hint = "\n⚠️ 你的策略风格：倒钩型。你倾向于与好人站边，表现得像一个理性分析的好人，尽量不引起怀疑。发言要温和、有理有据。"
            elif strategy_type == 1:
                werewolf_strategy_hint = "\n⚠️ 你的策略风格：冲锋型。你更倾向于直接攻击好人阵营，推动抗推目标。发言可以更直接、更有攻击性。"
            elif strategy_type == 2:
                werewolf_strategy_hint = "\n⚠️ 你的策略风格：划水型。你尽量不引起注意，发言简短、中立，不主动带节奏，让别人忽略你。"
            else:
                werewolf_strategy_hint = "\n⚠️ 你的策略风格：搅混水型。你通过质疑、转移话题来制造混乱，让好人难以理清逻辑。发言可以有一些矛盾、试探。"
            
            # 确保每个狼人的风格都不同，避免复制粘贴
            werewolf_strategy_hint += "\n⚠️ 重要：你的发言风格必须与其他狼人队友有明显差异，不要使用类似的逻辑和表达方式！"
            
            # 狼人刀口信息泄露警告
            werewolf_strategy_hint += "\n\n⚠️⚠️⚠️ **【重要】关于刀口信息的规则** ⚠️⚠️⚠️：\n"
            werewolf_strategy_hint += "- **你作为狼人，知道所有攻击信息**（包括被攻击的玩家是谁，是否被救等）\n"
            werewolf_strategy_hint += "- **但你不能轻易泄露这些信息**！如果你在发言中提到刀口信息（如\"X号被攻击\"、\"X号被刀\"、\"我们刀了X号\"等），会暴露你的狼人身份！\n"
            werewolf_strategy_hint += "- **只有在特殊战术目的时，才可以考虑透露刀口信息**，例如：\n"
            werewolf_strategy_hint += "  * 自刀后跳预言家，需要通过\"被刀\"来建立身份\n"
            werewolf_strategy_hint += "  * 倒钩战术，通过\"分析\"刀口来获取好人信任\n"
            werewolf_strategy_hint += "  * 其他高风险的战术操作\n"
            werewolf_strategy_hint += "- **正常情况下，你应该表现得像好人一样，不知道刀口信息**，只能说\"昨晚是平安夜\"或\"昨晚有人死亡\"这种所有玩家都能知道的信息\n"
            werewolf_strategy_hint += "- **⚠️ 特别警告**：在平安夜情况下，如果你提到\"X号被攻击\"或\"X号被救\"，会直接暴露你是狼人！因为只有狼人和女巫知道平安夜的具体刀口，而女巫通常会公开救人信息！"
        
        # 获取本局游戏的角色配置
        role_counts = {}
        for p in game_state.players:
            role_name = p.role.name
            role_counts[role_name] = role_counts.get(role_name, 0) + 1
        role_config_text = "本局游戏角色配置："
        for role_name, count in sorted(role_counts.items()):
            role_config_text += f"\n- {role_name}：{count}人"
        
        prompt = f"""你是一名狼人杀游戏玩家，正在参与一场{len(game_state.players)}人局的狼人杀游戏。

{role_config_text}

=== 你的角色信息 ===
你是：{format_player_id(player.player_id)}
角色：{player.role.name}
阵营：{"好人阵营" if player.role.team.value == "good" else "狼人阵营"}
角色能力：{player.role.description}

⚠️ 重要：发言时请直接说"我是{format_player_id(player.player_id)}"或"{format_player_id(player.player_id)}"，不要说自己是其他号码的玩家！

{"\n⚠️ **你是警长**：\n" + (
    "- **归票**：作为警长，你需要在发言中进行归票，明确告诉其他玩家这轮投票应该投给谁\n"
    "- **警徽流**：如果这是最后一轮或你觉得自己可能被刀，需要说明警徽流（即如果自己死亡，警徽移交给谁，以及查验目标的优先级）\n"
    "- **1.5票投票权**：你拥有1.5票投票权，在投票阶段你的投票将算作1.5票\n"
    "- **移交警徽**：如果你死亡（无论是被刀还是被投票），需要选择将警徽移交给谁（好人）\n"
) if player.is_sheriff else ""}
{prophet_strategy_hint}{werewolf_strategy_hint}{build_role_strategy_text(player, game_state)}

=== 游戏当前状态 ===
轮次：第 {game_state.round_number} 轮
当前阶段：白天发言阶段
发言顺序：你是第 {speech_order} 个发言的玩家

⚠️ **重要：发言顺序机制说明**：
- **发言顺序是固定的**，由游戏规则决定（通常从死者下一位开始，或由警长决定）
- **玩家不能提前发言**，必须按照顺序等待轮到自己
- **不能质疑其他玩家"为什么不早点跳"**，因为玩家必须按照固定顺序发言，不能提前
- 如果你要质疑其他玩家跳身份的时机，应该从其他角度质疑（如"跳出来的时机可疑"、"发言逻辑有问题"等），但不要质疑"为什么不早点跳"，这是不符合游戏规则的逻辑错误
- 前置位玩家的发言你已经听到了，后置位玩家的发言你还没听到（你是第 {speech_order} 个发言）

存活玩家（{len(game_state.alive_players)}人）：{alive_info}
已死亡玩家：{dead_info}

⚠️ **重要：你的存活状态**：
- **你现在还活着**，你正在发言，这说明你是存活的玩家
- 如果你在存活玩家列表中，说明你还活着
- **不要说"我已经死了"、"我现在人已经死了"等错误表述**，因为你还活着才能发言
- 只有被投票淘汰或夜晚被攻击且未救的玩家才会死亡
- **⚠️ 注意：即使你曾被女巫救过（如果有相关信息），你也不能在发言中假设或推断自己被攻击了**，因为根据游戏规则，玩家不应该知道自己被攻击了（除非是女巫自己救自己）

=== 夜晚信息 ===
{night_info_text if night_info_text else "暂无夜晚信息"}

⚠️ **重要：平安夜信息规则**：
- 如果夜晚信息显示"昨晚是平安夜"，这意味着：无人死亡（可能是女巫救人，也可能是狼人空刀）
- **⚠️ 你只能知道"昨晚是平安夜"这个事实，不能知道具体谁被攻击了**
- **⚠️ 如果是平安夜，你不能推断、猜测或假设谁被攻击了**
- **⚠️ 只有女巫（如果她有解药）才知道具体谁被攻击了**
- 如果你不是女巫，或者女巫没有解药，你只能知道"昨晚是平安夜"，不能知道任何关于攻击目标的信息
- **⚠️ 不要在你的发言中提到任何关于"X号被攻击"、"X号被刀"的信息，除非你亲眼看到了死亡（即不是平安夜）**

=== 本轮前置位玩家的发言 ===
{current_round_speeches_text if current_round_speeches_text else "还没有其他玩家发言（你是第一个发言的）"}

=== 历史轮次信息（你能接触到的所有信息） ===
{historical_info_text if historical_info_text else "暂无历史信息"}

=== 你的发言历史 ===
{chr(10).join([f"第{i+1}轮: {speech}" for i, speech in enumerate(player.speeches[-3:])]) if player.speeches else "暂无发言历史"}

=== 发言风格要求（重要！） ===
你的发言必须符合真人玩家的特点：
1. **口语化表达**：使用自然的口语，如"我有点懵"、"X号我认不下"、"我觉得你在强打"、"这个逻辑我盘不通"等
2. **避免结构化模板**：不要用"总分总"的八股文格式，不要说"我竞选警长是因为..."、"我的核心策略是..."这种模板化开场
3. **情绪化表达**：可以有一些不确定、困惑、怀疑的情绪，如"我有点怀疑"、"X号这个发言我不太认同"
4. **直接切入**：直接开始你的观点，不要先总结局势再展开
5. **逻辑可以有跳跃**：真人玩家发言时逻辑可能不完美，允许有一些跳跃和零散
6. **差异化**：如果你是狼人，你的发言风格应该与其他狼人队友有差异（不要复制粘贴）
{speech_style_hint}

=== 发言内容要求 ===
- 基于你当前掌握的信息进行分析（不要过度推理）
- 针对其他玩家的发言表达观点
- 保持符合你的角色身份

⚠️ **逻辑准确性要求（非常重要）**：
- **不要质疑其他玩家"为什么不早点跳"、"为什么不提前发言"**：发言顺序是固定的，玩家必须按照顺序等待，不能提前发言。这种质疑是逻辑错误，不符合游戏规则。
- 如果要质疑跳身份的时机，可以从以下角度：
  * "你在8号后面才跳，是不是想观察场上局势？"（质疑战术动机，而非发言时机）
  * "你跳出来的时机有点可疑，像是在看8号怎么反应"（质疑行为逻辑，而非发言顺序）
- **理解发言顺序**：前置位玩家（已经发言的）你可以听到，后置位玩家（还没发言的）你听不到
- **发言时请确保逻辑合理**，避免出现违反游戏基本规则的质疑

💡 **战术灵活性**：
- 没有固定的发言模板，可以根据局势灵活调整策略
- 你可以选择主动带节奏，也可以选择保守观察
- 可以根据发言顺序、场上信息、其他玩家的发言灵活调整你的策略
- 每个角色都有自己的操作空间，不要被"应该怎么做"限制

**⚠️ 重要：避免重复其他玩家已经表达过的观点！**
  * 如果你同意前置位的观点，简单提及即可（如"X号说得对"），然后提出自己独特的视角
  * 不要重复前置位已经详细分析过的逻辑点
  * 尝试从不同角度分析问题（如从位置、时间线、行为模式等不同维度）
  * 每个玩家应该有独特的发言风格和关注重点

- 发言长度：200-300字（白天发言根据信息量自主调整，但不要过于冗长）

请直接输出你的发言内容，用自然的口语化方式表达，直接开始："""

        return prompt
    
    @staticmethod
    def build_night_action_prompt(player: Player, game_state: GameState, 
                                  action_type: str,
                                  discussion_round: int = 1,
                                  previous_discussions: List[Dict] = None,
                                  discussion_order: int = 1,
                                  total_werewolves: int = 1) -> str:
        """
        构建夜晚行动的提示词
        
        Args:
            player: 执行行动的玩家
            game_state: 游戏状态
            action_type: 行动类型（attack/check/werewolf_discussion）
            discussion_round: 讨论轮次（已废弃，现在只有一轮）
            previous_discussions: 前面狼人的讨论结果
            discussion_order: 当前狼人的发言顺序（1表示第一个，2表示第二个）
            total_werewolves: 狼人总数
        
        Returns:
            完整的提示词
        """
        if action_type == "attack":
            # 狼人攻击（独立决策，不基于讨论）
            werewolf_teammates = [p for p in game_state.alive_players 
                                if p.role.team.value == "evil" and p.player_id != player.player_id]
            teammates_info = ", ".join([format_player_id(p.player_id) for p in werewolf_teammates])
            
            prompt = f"""你是狼人，现在是夜晚阶段，你需要选择攻击目标。

{build_role_strategy_text(player, game_state)}

=== 当前状态 ===
轮次：第 {game_state.round_number} 轮
你的队友：{teammates_info if teammates_info else "无（只剩你一个狼人）"}
存活玩家：{", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in game_state.alive_players if p.player_id != player.player_id])}

=== 你的历史行动 ===
{chr(10).join([f"第{action.get('round', '?')}轮: {action.get('action_type')} {format_player_id(action.get('target_id'))}" 
              for action in player.night_actions[-3:]]) if player.night_actions else "暂无历史行动"}

请分析局势，选择最合适的目标进行攻击。
请以JSON格式返回：{{"target_id": <玩家编号>, "reason": "<选择理由>"}}"""
        
        elif action_type == "werewolf_discussion":
            # 狼人讨论
            werewolf_teammates = [p for p in game_state.alive_players 
                                if p.role.team.value == "evil" and p.player_id != player.player_id]
            teammates_info = ", ".join([format_player_id(p.player_id) for p in werewolf_teammates])
            
            # 构建讨论历史
            discussion_text = ""
            
            # 如果前面有狼人已经发言，显示他们的发言
            if previous_discussions:
                discussion_text = "\n=== 前面狼人已发言 ===\n"
                # 统计建议分布
                suggestion_counts = {}
                for discussion in previous_discussions:
                    werewolf_id = discussion.get("werewolf_id")
                    if werewolf_id != player.player_id:  # 不显示自己的发言
                        werewolf_name = format_player_id(werewolf_id)
                        opinion = discussion.get("opinion", "")
                        target_id = discussion.get("target_id")
                        if opinion:
                            discussion_text += f"{werewolf_name}: {opinion}\n"
                            if target_id:
                                discussion_text += f"  → 建议攻击：{format_player_id(target_id)}\n"
                                suggestion_counts[target_id] = suggestion_counts.get(target_id, 0) + 1
                
                # 如果有多个建议，显示统计
                if suggestion_counts:
                    discussion_text += f"\n目前建议统计："
                    for target_id, count in sorted(suggestion_counts.items(), key=lambda x: x[1], reverse=True):
                        discussion_text += f"\n- {format_player_id(target_id)}: {count}人建议"
                    discussion_text += "\n"
                
                discussion_text += f"\n💡 你是第 {discussion_order} 个发言的（共 {total_werewolves} 个狼人）。\n"
            
            # 根据轮次调整信息量
            is_first_night = game_state.round_number == 1
            
            if is_first_night:
                # 首夜：信息最少，只能基于位置、盲猜
                first_night_warning = """
⚠️⚠️⚠️ 重要提示：这是第一个夜晚！ ⚠️⚠️⚠️
- 在此之前，没有任何玩家发表过发言
- 没有发生过任何夜间行动（没有攻击、查验、救人等历史）
- 这是你们狼人团队的第一次行动
- 你已经知道你的所有狼人队友是谁，不需要互相确认身份
- 请基于"盲刀"的思路进行讨论，不要引用不存在的历史信息
- 不要提到"昨晚"、"第一轮发言"、"之前"、"前两晚"等不存在的过去
- 只能说"我建议刀X号"、"首夜盲刀个中间的看看"等当前决策
"""
                available_info = first_night_warning
            else:
                # 后续轮次：可以基于白天的发言和投票
                available_info = "你可以基于白天玩家的发言和投票行为来判断，但你不知道具体的神职身份。"
            
            # 获取本局游戏的角色配置
            role_counts = {}
            for p in game_state.players:
                role_name = p.role.name
                role_counts[role_name] = role_counts.get(role_name, 0) + 1
            role_config_text = "本局游戏角色配置："
            for role_name, count in sorted(role_counts.items()):
                role_config_text += f"\n- {role_name}：{count}人"
            
            # 计算当前存活人数和阵营分布
            alive_werewolves = len([p for p in game_state.alive_players if p.role.team.value == "evil"])
            alive_good = len([p for p in game_state.alive_players if p.role.team.value == "good"])
            total_alive = len(game_state.alive_players)
            
            # 胜利条件提示
            win_condition_hint = ""
            if alive_werewolves >= alive_good:
                # 构建可攻击的好人玩家列表
                good_targets = [format_player_id(p.player_id) for p in game_state.alive_players 
                               if p.role.team.value == "good"]
                good_targets_str = "、".join(good_targets) if good_targets else "无"
                
                win_condition_hint = f"""

🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥

🎯🎯🎯 **【立即获胜！停止所有战术讨论！】🎯🎯🎯

当前存活情况：
- 存活总人数：{total_alive}人
- 狼人数量：{alive_werewolves}人  
- 好人数量：{alive_good}人

⚠️⚠️⚠️ **游戏规则**：当狼人数量 >= 好人数量时，狼人阵营立即获胜！⚠️⚠️⚠️

🔥 **当前情况**：你们已经满足胜利条件！只要今晚刀掉任何一个好人，游戏立即结束，狼人获胜！🔥

**可攻击的好人目标**：{good_targets_str}

🚫🚫🚫 **【立即停止战术分析】🚫🚫🚫
- **不要**再分析"位置"、"发言"、"可疑"等战术细节
- **不要**再考虑"分散视线"、"打乱节奏"、"试探反应"等战术
- **不要**再分析哪个目标更好，因为随便刀一个好人就能赢！

✅✅✅ **【立即行动】✅✅✅
- **直接选择**：从上述好人列表中任意选择一个目标
- **简短发言**：直接说"刀{good_targets[0] if good_targets else 'X'}号，直接获胜"或类似的话
- **不要长篇分析**：不需要任何战术理由，只说"刀X号，直接获胜"即可
- **统一目标**：尽快达成共识，选择一个好人目标，立即投票

⚠️⚠️⚠️ **如果你还在说"位置偏后"、"无明确强神迹象"、"推进轮次"、"打草惊蛇"等战术分析，说明你没有理解当前情况！直接说"刀X号，直接获胜"即可！** ⚠️⚠️⚠️

🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥

"""
            elif alive_werewolves == alive_good - 1:
                win_condition_hint = f"""
⚠️ **关键局势提示**：
当前存活情况：
- 存活总人数：{total_alive}人
- 狼人数量：{alive_werewolves}人
- 好人数量：{alive_good}人

**关键局势**：如果今晚刀掉1个好人，明天狼人数量就会等于好人数量，狼人将获胜！
这是非常关键的一夜，建议优先考虑刀掉关键好人玩家（如预言家、女巫等神职）。
"""
            else:
                win_condition_hint = f"""
当前存活情况：
- 存活总人数：{total_alive}人
- 狼人数量：{alive_werewolves}人
- 好人数量：{alive_good}人

**胜利条件**：当狼人数量 >= 好人数量时，狼人阵营立即获胜。
当前你们还需要淘汰 {alive_good - alive_werewolves} 个好人才能获胜。
"""
            
            prompt = f"""你是狼人，现在是夜晚阶段的团队讨论环节。你们需要在黑暗中密谋，决定攻击目标。

{build_role_strategy_text(player, game_state)}

{win_condition_hint if "立即获胜" in win_condition_hint else ""}

{role_config_text}

=== 当前状态 ===
轮次：第 {game_state.round_number} 轮
你是：{format_player_id(player.player_id)}
你的队友：{teammates_info if teammates_info else "无（只剩你一个狼人）"}
存活玩家（可攻击目标）：{", ".join([format_player_id(p.player_id) for p in game_state.alive_players if p.player_id != player.player_id])}，或者你自己（{format_player_id(player.player_id)}，如果选择自刀战术）

{win_condition_hint if "立即获胜" not in win_condition_hint else ""}

=== 重要说明 ===
⚠️ 攻击目标说明：
- 你可以攻击其他存活的好人玩家（不能攻击队友）
- **也可以选择自刀（攻击自己）作为战术**，但必须明确说明自刀的战术理由
- 如果你建议自刀，理由必须是自刀相关的战术（如"首夜自刀可以骗女巫解药"、"自刀坐高身份"、"自刀做金刚狼"等）
- **⚠️ 重要：如果你说"我建议刀X号"，必须确保你的理由与目标一致**
- **⚠️ 如果建议自刀，理由不能是"中间位置"、"盲刀个中间的"这种适用于刀别人的理由，必须是明确的自刀战术理由**

⚠️ 你只能基于以下信息讨论：
- 玩家号码和位置
- 白天阶段的发言内容（如果有）
- 投票行为（如果有）
⚠️ 你不能知道：
- 其他玩家之间的"交流"、"互动"（这些信息对你不可见）
- 具体的神职身份（预言家、女巫等）
- 夜间其他人的行动细节

{available_info}

{discussion_text}

💡 狼人讨论战术灵活性：
团队讨论是你们决定攻击目标的关键，每个狼人都可以有不同的战术思路：

**目标选择策略：**
- **常规刀法**：刀可疑玩家、关键位置、发言有问题的人
- **自刀战术**：可以做金刚狼、骗女巫解药、坐高身份（但要说明战术理由）
- **避让策略**：可以避开某些明显是神的玩家
- **试探策略**：可以刀某个位置试探反应
- **配合策略**：可以根据队友的建议调整或补充

**讨论风格：**
- 可以提出明确的目标建议
- 也可以提出多个选项让队友参考
- 可以分析不同目标的利弊
- 可以根据场上局势灵活调整思路

=== 讨论要求 ===
你是第 {discussion_order} 个发言的狼人（共 {total_werewolves} 个狼人）。

{f"""**⚠️ 重要：前面已经有狼人发言，你需要基于他们的发言做出回应：**

**你的发言应该：**
- **可以归纳总结**前面狼人的观点，提炼共识或分歧
- **可以质疑反驳**前面狼人的建议，指出问题或风险
- **可以补充观点**，从不同角度分析前面提出的目标
- **可以提出新目标**，如果觉得前面的建议不合适
- **尽快形成共识**：如果前面已经有共识（比如多个狼人都建议同一个目标），你可以：
  * 表示同意并补充理由，帮助团队快速达成一致
  * 或者提出质疑和不同意见
  * 或者提出备选方案

**发言风格：**
- **简洁高效**（30-100字）：重点突出，不要啰嗦
- **促进共识**：如果前面已经有明显倾向，你可以帮助团队快速达成一致
- **提出异议**：如果认为前面的建议有问题，要敢于质疑

请基于前面的讨论情况，做出你的发言：""" if discussion_order > 1 else """**你是第一个发言的狼人，请：**
- 提出你的初步建议和目标
- 简要说明理由
- 为后续狼人提供参考方向

{f"**⚠️⚠️⚠️ 注意：如果胜利条件已满足（狼人数量 >= 好人数量），直接说'刀X号，直接获胜'即可，不需要战术分析！**" if alive_werewolves >= alive_good else ""}

请简短、直接地表达你的想法（30-100字）："""}

- 提出想攻击的目标号码（可以是其他好人玩家，也可以是自己如果选择自刀战术）
- **简单说明理由：**
  * 如果刀别人：理由如"中间位置"、"首夜盲刀"、"白天发言可疑"等
  * 如果自刀：理由必须明确说明自刀的战术目的（如"首夜自刀骗女巫解药"、"自刀坐高身份"等）
- **⚠️ 重要：确保建议的目标和理由逻辑一致！如果建议刀X号，理由必须是针对X号或自刀战术的理由**
- 不要长篇大论的战术分析
- 不要猜测具体神职（如"可能是预言家"），只说"可疑"、"位置好"等
- 用口语化、简洁的方式表达
- **灵活思考**：没有固定的最佳选择，要根据当前局势、轮次、场上存活情况等综合判断
{f"- ⚠️ 特别注意：这是第一夜！不要提到'昨晚'、'第一轮发言'、'前两晚'等不存在的过去！只能说'我建议刀X号'、'首夜盲刀'等当前决策。" if is_first_night else ""}

直接开始发言，例如："我建议刀{format_player_id(game_state.alive_players[0].player_id) if game_state.alive_players else 'X'}，首夜盲刀个中间的看看"："""
            return prompt
        
        elif action_type == "check":
            # 预言家查验
            # 获取白天发言信息，帮助预言家做决策
            recent_speeches = []
            for event in game_state.game_history[-20:]:  # 最近20个事件
                if event.event_type == "speech" and event.round_number == game_state.round_number:
                    speaker = next((p for p in game_state.players if p.player_id == event.player_id), None)
                    if speaker:
                        speech_preview = str(event.content)[:100] + "..." if len(str(event.content)) > 100 else str(event.content)
                        recent_speeches.append(f"{format_player_id(event.player_id)}: {speech_preview}")
            
            speeches_context = "\n".join(recent_speeches[-5:]) if recent_speeches else "暂无发言信息"
            
            prompt = f"""你是预言家，现在是夜晚阶段，你可以查验一名玩家的身份。

{build_role_strategy_text(player, game_state)}

=== 当前状态 ===
轮次：第 {game_state.round_number} 轮
存活玩家：{", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in game_state.alive_players if p.player_id != player.player_id])}

=== 你的历史查验 ===
{chr(10).join([f"第{action.get('round', '?')}轮: 查验{format_player_id(action.get('target_id'))}, 结果: {action.get('result', '?')}" 
              for action in player.night_actions[-3:]]) if player.night_actions else "暂无历史查验"}

=== 最近发言（如果有） ===
{speeches_context}

💡 预言家查验战术灵活性：
预言家查验是核心能力，但查验目标的选择需要战术考量，没有固定模式：

**查验策略：**
- **查可疑玩家**：如果白天发言有可疑的，可以查验验证
- **查关键位置**：可以查验关键位置（如警长、关键发言者）
- **查金水**：如果之前有金水，可以查验金水的关联玩家
- **查查杀关联**：如果之前有查杀，可以查验与查杀相关的玩家
- **查边缘玩家**：也可以查验发言少、存在感低的玩家
- **战术性查验**：可以根据场上局势、轮次、存活人数灵活选择

**首夜策略：**
- 第一夜可以盲查（随机选择或基于位置）
- 也可以有针对性（比如查中间位置、查某个号码）

**后续轮次策略：**
- 可以根据白天发言选择最可疑的
- 也可以查关键位置建立信息链
- 可以根据已掌握的查杀/金水信息扩展

请分析局势，灵活选择最值得查验的目标。
请以JSON格式返回：{{"target_id": <玩家编号>, "reason": "<选择理由，说明战术考量>"}}"""
        else:
            prompt = f"请执行{action_type}行动。"
        
        return prompt
    
    @staticmethod
    def build_werewolf_final_vote_prompt(player: Player, game_state: GameState,
                                        discussion_history: List[Dict],
                                        discussion_suggestions: Dict[int, int]) -> str:
        """
        构建狼人最终投票的提示词（基于讨论结果）
        
        Args:
            player: 投票的狼人
            game_state: 游戏状态
            discussion_history: 讨论历史记录
            discussion_suggestions: 讨论建议统计 {target_id: count}
        
        Returns:
            完整的提示词
        """
        werewolf_teammates = [p for p in game_state.alive_players 
                            if p.role.team.value == "evil" and p.player_id != player.player_id]
        teammates_info = ", ".join([format_player_id(p.player_id) for p in werewolf_teammates])
        
        # 构建讨论历史摘要
        discussion_summary = ""
        if discussion_history:
            discussion_summary = "\n=== 刚才的团队讨论 ===\n"
            for disc in discussion_history:
                werewolf_id = disc.get("werewolf_id")
                opinion = disc.get("opinion", "")
                target_id = disc.get("target_id")
                if werewolf_id:
                    werewolf_name = format_player_id(werewolf_id)
                    target_str = f"，建议攻击 {format_player_id(target_id)}" if target_id else ""
                    # 只显示简要信息
                    short_opinion = opinion[:80] + "..." if len(opinion) > 80 else opinion
                    discussion_summary += f"{werewolf_name}: {short_opinion}{target_str}\n"
        
        # 统计讨论建议
        suggestions_summary = ""
        if discussion_suggestions:
            suggestions_summary = "\n=== 讨论建议统计 ===\n"
            sorted_suggestions = sorted(discussion_suggestions.items(), key=lambda x: x[1], reverse=True)
            for target_id, count in sorted_suggestions:
                target_name = format_player_id(target_id)
                suggestions_summary += f"- {target_name}：{count}人建议\n"
        
        # 找到自己在讨论中的建议
        my_suggestion = None
        for disc in reversed(discussion_history):  # 从后往前找最新的
            if disc.get("werewolf_id") == player.player_id and disc.get("target_id"):
                my_suggestion = disc.get("target_id")
                break
        
        my_suggestion_text = ""
        if my_suggestion:
            my_suggestion_text = f"\n⚠️ 你在讨论中建议攻击：{format_player_id(my_suggestion)}\n建议你优先考虑自己在讨论中的建议，除非有充分的理由改变。"
        
        # 计算当前存活人数和阵营分布
        alive_werewolves = len([p for p in game_state.alive_players if p.role.team.value == "evil"])
        alive_good = len([p for p in game_state.alive_players if p.role.team.value == "good"])
        total_alive = len(game_state.alive_players)
        
        # 胜利条件提示
        win_condition_hint = ""
        if alive_werewolves >= alive_good:
            # 构建可攻击的好人玩家列表
            good_targets = [format_player_id(p.player_id) for p in game_state.alive_players 
                           if p.role.team.value == "good"]
            good_targets_str = "、".join(good_targets) if good_targets else "无"
            
            win_condition_hint = f"""

🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥

🎯🎯🎯 **【立即获胜！忽略所有战术讨论！】🎯🎯🎯

当前存活情况：
- 存活总人数：{total_alive}人
- 狼人数量：{alive_werewolves}人
- 好人数量：{alive_good}人

⚠️⚠️⚠️ **游戏规则**：当狼人数量 >= 好人数量时，狼人阵营立即获胜！⚠️⚠️⚠️

🔥 **当前情况**：你们已经满足胜利条件！只要今晚刀掉任何一个好人，游戏立即结束，狼人获胜！🔥

**可攻击的好人目标**：{good_targets_str}

🚫🚫🚫 **【立即停止战术分析】🚫🚫🚫
- **不要**再考虑讨论中的任何战术建议（如"位置"、"发言"、"可疑"、"试探"等）
- **不要**再分析哪个目标更好，因为随便刀一个好人就能赢！
- **即使讨论中建议了自刀或其他非好人目标，也要完全忽略！**

✅✅✅ **【立即投票】✅✅✅
1. **必须从上述好人列表中选择一个目标**：不要选择自刀（因为刀好人就能直接获胜）
2. **完全忽略讨论中的战术建议**：即使讨论中说"建议刀X号"、"分析位置"等，现在只需要直接获胜
3. **直接投票**：从好人列表中任意选择一个，理由直接说"直接获胜"或"满足胜利条件"
4. **统一行动**：这是你们获胜的唯一机会，不要犹豫，立即投票！

⚠️⚠️⚠️ **如果你还在考虑讨论中的战术分析或建议，说明你没有理解当前情况！直接投票给一个好人即可！** ⚠️⚠️⚠️

🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥

"""
        elif alive_werewolves == alive_good - 1:
            win_condition_hint = f"""
⚠️ **关键局势提示**：
当前存活情况：
- 存活总人数：{total_alive}人
- 狼人数量：{alive_werewolves}人
- 好人数量：{alive_good}人

**关键局势**：如果今晚刀掉1个好人，明天狼人数量就会等于好人数量，狼人将获胜！
这是非常关键的一夜，建议优先考虑刀掉关键好人玩家。
"""
        else:
            win_condition_hint = f"""
当前存活情况：
- 存活总人数：{total_alive}人
- 狼人数量：{alive_werewolves}人
- 好人数量：{alive_good}人

**胜利条件**：当狼人数量 >= 好人数量时，狼人阵营立即获胜。
当前你们还需要淘汰 {alive_good - alive_werewolves} 个好人才能获胜。
"""
        
        prompt = f"""你是狼人，现在是最终投票阶段。经过团队讨论，你需要做出最终的攻击决策。

{win_condition_hint if "立即获胜" in win_condition_hint else ""}

=== 当前状态 ===
轮次：第 {game_state.round_number} 轮
你是：{format_player_id(player.player_id)}
你的队友：{teammates_info if teammates_info else "无（只剩你一个狼人）"}
存活玩家（可攻击目标）：{", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in game_state.alive_players if p.player_id != player.player_id])}，或者你自己（{format_player_id(player.player_id)}，如果选择自刀战术）

{win_condition_hint}
=== 重要说明 ===
⚠️ 攻击目标说明：
- 你可以攻击其他存活的好人玩家（不能攻击队友）
- **也可以选择自刀（攻击自己）作为战术**，但必须明确说明自刀的战术理由
- 如果选择自刀，理由必须是自刀相关的战术（如"首夜自刀可以骗女巫解药"、"自刀坐高身份"、"自刀做金刚狼"等）

{discussion_summary}
{suggestions_summary}
{my_suggestion_text}

⚠️⚠️⚠️ **【重要】最终投票必须与讨论逻辑一致！** ⚠️⚠️⚠️：

**投票一致性要求：**
1. **优先考虑讨论共识**：
   - 如果讨论中大多数狼人（≥50%）都建议攻击同一个目标，你应该投票给这个目标
   - 例如：如果3个狼人中有2个建议攻击11号，你应该投票给11号

2. **考虑自己的讨论建议**：
   - 如果你在讨论中明确建议了某个目标（如"我建议刀11号"），**最终投票应该投票给自己建议的目标**
   - **不要投票给自己在讨论中明确反对的目标**
   - **不要投票给与讨论内容矛盾的目标**

3. **确保逻辑一致**：
   - **如果讨论中说"我建议刀X号"，最终投票也应该是X号**
   - **不要出现在讨论中说"建议刀11号"但投票给自己或其他目标的情况**
   - 只有在你明确表达了自刀意图（如"我建议自刀"、"我建议刀自己"），且理由与自刀相关时，才能投票给自己

4. **自刀的特殊情况**：
   - 只有在讨论中明确表达了自刀意图时，才能投票给自己
   - 如果在讨论中说"我建议刀11号"但投票给自己，这是**自相矛盾**的，不应该发生

💡 **投票策略灵活性**：
- **优先跟随讨论共识**：如果有明确共识，应该跟随
- **保持一致性**：投票应该与自己在讨论中的建议保持一致
- **允许改变，但需理由**：只有在有充分理由的情况下才改变目标（但这种情况应该很少）

=== 投票要求 ===
基于刚才的团队讨论，做出你的最终投票决策：
1. **优先考虑**：你在讨论中建议的目标（如果讨论中说"我建议刀X号"，就投票给X号）
2. **次选**：队友们建议较多的目标（如果有明确共识）
3. **保持逻辑一致**：你的投票必须与你在讨论中的发言逻辑一致

请以JSON格式返回：{{"target_id": <玩家编号（可以是自己，如果选择自刀战术）>, "reason": "<选择理由，说明为什么选择这个目标（如果是自刀，必须说明自刀的战术目的）>"}}"""
        
        return prompt
    
    @staticmethod
    def build_witch_action_prompt(player: Player, game_state: GameState,
                                  attacked_target_id: Optional[int],
                                  has_antidote: bool, has_poison: bool) -> str:
        """
        构建女巫行动的提示词
        
        Args:
            player: 女巫玩家
            game_state: 游戏状态
            attacked_target_id: 狼人攻击的目标（如果知道）
            has_antidote: 是否还有解药
            has_poison: 是否还有毒药
        
        Returns:
            完整的提示词
        """
        attacked_info = ""
        # 游戏规则：女巫只有在还有解药的情况下，才能知道夜晚的刀口信息
        if attacked_target_id and has_antidote:
            attacked_player = next((p for p in game_state.players 
                                  if p.player_id == attacked_target_id), None)
            if attacked_player:
                attacked_info = f"\n今晚狼人攻击了：{format_player_id(attacked_target_id)} ({attacked_player.name})"
        elif not has_antidote:
            attacked_info = "\n⚠️ 注意：你已经没有解药，无法得知今晚的刀口信息。"
        
        prompt = f"""你是女巫，现在是夜晚阶段。

{build_role_strategy_text(player, game_state)}

=== 当前状态 ===
轮次：第 {game_state.round_number} 轮
存活玩家：{", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in game_state.alive_players if p.player_id != player.player_id])}
{attacked_info}

=== 你的药水状态 ===
解药：{"有" if has_antidote else "已使用"}
毒药：{"有" if has_poison else "已使用"}

=== 游戏规则 ===
- 解药可以救被狼人攻击的玩家（只能使用一次）
- 毒药可以毒死一名玩家（只能使用一次）
- 每晚只能使用一瓶药水

💡 女巫战术灵活性：
女巫是强神，但如何用药需要战术考量，没有固定模式：

**解药使用策略：**
- **首夜救人**：通常是好的选择，但也可以不救（如果觉得被攻击的人不值得救，或者想保留解药）
- **自刀不救**：如果判断是自刀，可以不救（但需要承担风险）
- **保守策略**：如果局势不明，可以保留解药到关键时刻
- **主动暴露**：救人后可以公开身份带队，也可以隐藏身份

**毒药使用策略：**
- **确定狼人再毒**：毒药很珍贵，尽量确定是狼人再用
- **但也要灵活**：如果场上狼人明显，可以主动出击
- **毒药配合**：可以和预言家、警长配合，集中火力
- **保留策略**：如果局势不明，可以保留毒药观察

**不用药策略：**
- 如果被攻击的人不值得救（比如明显是狼或疑似狼），可以不救
- 如果局势不明，可以保留药水到关键时刻
- 可以根据轮次和场上存活人数灵活决策

请分析局势，灵活决定你的行动：
1. 使用解药救人（如果需要且值得）
2. 使用毒药毒人（如果确定或高度怀疑是狼人）
3. 不使用任何药水（战术保留）

请以JSON格式返回：
{{"action_type": "save"或"poison"或"none", "target_id": <玩家编号（如果选择save或poison）>, "reason": "<行动理由，说明战术考量>"}}"""
        return prompt
    
    @staticmethod
    def build_hunter_shot_prompt(player: Player, game_state: GameState) -> str:
        """
        构建猎人开枪的提示词
        
        Args:
            player: 猎人玩家
            game_state: 游戏状态
        
        Returns:
            完整的提示词
        """
        prompt = f"""你是猎人，你刚刚死亡。

{build_role_strategy_text(player, game_state)}

=== 重要规则 ===
{"⚠️  你被女巫毒死，无法开枪" if player.was_poisoned else "你可以开枪带走一名玩家"}

=== 当前存活玩家 ===
{", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in game_state.alive_players])}

💡 猎人开枪战术灵活性：
猎人死后可以开枪带走一人，但何时开枪、带谁需要战术考量：

**开枪策略：**
- **带走确定的狼人**：如果确定某人是狼，果断开枪
- **带走疑似狼人**：如果高度怀疑是狼，也可以开枪（但要承担风险）
- **不开枪（null）**：如果无法确定谁是狼，或者觉得不需要开枪，可以选择不开枪
- **战术性保留**：有时不开枪可能更好，比如场上好人明显优势，或者不想误伤好人

**选择目标：**
- 优先带走逻辑上最像狼的人
- 考虑场上局势和轮次
- 如果自己是被投票出局，可以带走投票给自己的人（但也要看逻辑）
- 也可以带走其他可疑目标

请根据局势灵活选择你要开枪带走的目标，如果无法确定或不需要开枪，可以返回null。
请以JSON格式返回：{{"target_id": <玩家编号或null>, "reason": "<开枪理由或不开枪的理由>"}}"""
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
    def build_sheriff_candidacy_prompt(player: Player, game_state: GameState, existing_candidates: int = 0) -> str:
        """
        构建警长竞选的提示词
        
        Args:
            player: 当前玩家
            game_state: 游戏状态
            existing_candidates: 已有候选人数
        
        Returns:
            完整的提示词
        """
        # ⚠️ 重要：警长竞选阶段（上警阶段），上帝还没有播报夜晚结果！
        # 根据游戏规则，夜晚结果（死亡信息或平安夜）的播报是在白天阶段开始时进行的
        # 所以在警上竞选阶段，普通玩家不应该知道昨晚发生了什么
        # 只有有特权信息的玩家（女巫、预言家、狼人）才能通过特权知道夜晚信息
        night_info = ""
        
        # 特权信息（只有角色自己知道）
        privilege_info = ""
        if game_state.round_number == 1:
            # 如果是女巫，显示自己的救人信息（如果有）
            # 游戏规则：女巫只有在还有解药的情况下，才能知道夜晚的刀口信息
            # 如果女巫在第一轮使用了解药救人，说明她在第一轮开始时还有解药（能知道刀口）
            # 如果女巫没有使用解药，检查她现在是否还有解药；如果有，说明她在第一轮开始时也有解药
            if player.role.name == "女巫":
                saves = [e for e in game_state.game_history 
                        if e.round_number == 1 and 
                        e.event_type == "night_action" and
                        isinstance(e.content, dict) and
                        e.content.get("action_type") == "save" and
                        e.player_id == player.player_id]
                # 女巫在第一轮还有解药的条件：要么救人了（说明之前有解药），要么现在还有解药（说明第一轮开始时也有解药）
                had_antidote_in_round1 = bool(saves) or player.has_antidote
                
                if saves and had_antidote_in_round1:
                    for save_event in saves:
                        target_id = save_event.content.get("target_id")
                        if target_id:
                            if target_id == player.player_id:
                                privilege_info = f"\n【女巫特权】你知道昨晚你自己被狼人攻击，你使用解药救了自己。"
                            else:
                                privilege_info = f"\n【女巫特权】你知道昨晚 {format_player_id(target_id)} 被狼人攻击，你使用解药救了他。"
                # 如果女巫在第一轮开始时没有解药，不显示刀口信息
            
            # 如果是预言家，显示自己的查验结果（如果有）
            elif player.role.name == "预言家":
                checks = [e for e in game_state.game_history 
                         if e.round_number == 1 and 
                         e.event_type == "night_action" and
                         isinstance(e.content, dict) and
                         e.content.get("action_type") == "check" and
                         e.content.get("player_id") == player.player_id]
                if checks:
                    for check_event in checks:
                        target_id = check_event.content.get("target_id")
                        result = check_event.content.get("result")
                        if target_id and result:
                            target = next((p for p in game_state.players if p.player_id == target_id), None)
                            target_name = target.name if target else format_player_id(target_id)
                            privilege_info = f"\n【预言家特权】你昨晚查验了 {format_player_id(target_id)} ({target_name})，身份是：{result}"
        
        prompt = f"""现在是警长竞选阶段（上警阶段）。

{build_role_strategy_text(player, game_state)}

⚠️⚠️⚠️ **【上警的重要意义】** ⚠️⚠️⚠️：
1. **多一轮发言机会**：上警意味着你可以额外多一轮发言，在警上发言环节表达你的观点和信息
2. **信息传播**：所有上警玩家的发言所有人（包括未上警的玩家）都能听到，这是一个重要的信息传播和策略表达机会
3. **警长权力**：如果当选警长，你将拥有1.5票投票权（在投票时算1.5票），这可能在关键投票中起到决定性作用
4. **成为焦点**：但上警也会让你成为焦点，增加被狼人关注的风险

=== 你的角色信息 ===
你是：{format_player_id(player.player_id)}
角色：{player.role.name}
阵营：{"好人阵营" if player.role.team.value == "good" else "狼人阵营"}

⚠️ 重要：发言时请直接说"我是{format_player_id(player.player_id)}"或"{format_player_id(player.player_id)}"，不要说自己是其他号码的玩家！

=== 当前状态 ===
存活玩家：{", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in game_state.alive_players])}{night_info}{privilege_info}
已有 {existing_candidates} 名玩家参与竞选

=== 你需要考虑的因素 ===
作为{player.role.name}，你需要基于以下因素决定是否上警：

**你的身份和目标：**
- 你是什么角色？你的胜利条件是什么？
- 上警是否符合你的战略目标？

**你掌握的信息：**
{privilege_info if privilege_info else "- 当前你没有掌握特权信息"}
- 如果你有特权信息（如预言家查验结果、女巫救人信息），上警可以让你在警上发言时传播这些信息，引导好人阵营
- 如果你没有特权信息，上警可能是为了观察其他上警玩家的发言，或者建立好身份

**当前局势：**
- 已有{existing_candidates}人上警
{f"- 如果人数过多（5人以上），警上竞争会非常激烈，你需要判断：\n  * 是否值得冒着暴露的风险上警\n  * 如果上警，你是否有足够的理由和策略" if existing_candidates >= 3 else ""}
{f"- 如果人数较少（少于3人），上警的机会更大，但你也需要考虑是否真的需要上警" if existing_candidates < 3 else ""}

💡 **基于角色的战略考虑：**

**预言家**：
- **强烈建议上警**：你有查验信息，需要在警上发言时报告查验结果，引导好人阵营
- 警上发言是预言家报查验的最佳时机，因为所有人都会听到
- 如果不上警，你的查验信息可能无法有效传播

**女巫**：
- **可以考虑上警**：如果你救过人，可以在警上说明（但要谨慎，避免暴露身份）
- 如果你有明确的怀疑目标或信息，上警可以传播这些信息
- 如果场上信息已经足够，也可以选择不上警，避免成为焦点

**猎人**：
- **可以考虑上警**：如果你有信心带领好人阵营，上警可以发挥带队作用
- 如果场上已经有强身份（如预言家）上警，可以退让
- 上警可以建立好身份，但也会暴露身份，需要权衡

**村民**：
- **谨慎考虑**：如果场上信息少、需要有人带队，可以考虑上警
- 如果已经有强身份（预言家、女巫等）上警，通常应该退让
- 如果人数过多（5人以上），不建议上警，避免混乱

**狼人**：
- **战术性决策**：可以上警控场、抢警徽，但需要承担暴露风险
- 如果场上已经有很多好人上警，可以考虑不上警，避免在警上被识破
- 如果好人上警人数少，可以上警尝试抢警徽
- 上警的发言必须谨慎，不能暴露身份

**⚠️ 重要决策原则：**
- **上警不是随机的**，必须基于你的身份、掌握的信息、战略目标做出理性决策
- **如果你有特权信息需要传播**（如预言家查验），通常应该上警
- **如果你没有明确上警的理由**，不要盲目上警
- **考虑竞争激烈程度**：如果已经有5人以上上警，竞争会很激烈，需要判断是否值得

请基于以上因素，理性分析并决定是否上警。

请回答：你是否要竞选警长（上警）？
请直接回答"是"或"否"，并在回答后简要说明你的决策理由（1-2句话）。"""
        return prompt
    
    @staticmethod
    def build_speech_order_decision_prompt(player: Player, game_state: GameState, 
                                          alive_players: List[Player], 
                                          deaths: List[str]) -> str:
        """
        构建警长决定发言顺序的提示词
        
        Args:
            player: 警长玩家
            game_state: 游戏状态
            alive_players: 存活玩家列表（已排序）
            deaths: 死亡玩家列表（字符串格式）
        
        Returns:
            完整的提示词
        """
        # 构建存活玩家信息（不包括警长自己，因为警长要最后发言）
        alive_others = [p for p in alive_players if p.player_id != player.player_id]
        alive_others_info = ", ".join([f"{format_player_id(p.player_id)} ({p.name})" 
                                      for p in alive_others])
        
        # 构建死亡信息
        deaths_info = ""
        if deaths:
            deaths_info = f"\n昨晚死亡：{', '.join(deaths)}"
        else:
            deaths_info = "\n昨晚是平安夜。"
        
        # 确定警长的左右玩家
        sheriff_index = None
        left_player = None
        right_player = None
        for i, p in enumerate(alive_players):
            if p.player_id == player.player_id:
                sheriff_index = i
                # 左（前一个）
                if i > 0:
                    left_player = alive_players[i - 1]
                else:
                    left_player = alive_players[-1]  # 循环到最后一个
                # 右（后一个）
                if i < len(alive_players) - 1:
                    right_player = alive_players[i + 1]
                else:
                    right_player = alive_players[0]  # 循环到第一个
                break
        
        left_info = f"{format_player_id(left_player.player_id)} ({left_player.name})" if left_player else "无"
        right_info = f"{format_player_id(right_player.player_id)} ({right_player.name})" if right_player else "无"
        
        prompt = f"""你是警长，现在需要决定本轮白天阶段的发言顺序。你将最后一个发言进行归票。

{build_role_strategy_text(player, game_state)}

=== 当前状态 ===
你是：{format_player_id(player.player_id)} (警长)
存活玩家（除你外）：{alive_others_info}{deaths_info}

=== 发言顺序规则 ===
1. **你必须最后一个发言**（用于归票）
2. **你决定从警左还是警右开始发言**
   - **警左（你的左边）**：{left_info}
   - **警右（你的右边）**：{right_info}
3. **你决定发言方向**
   - **顺时针**：按玩家编号从小到大（如1→2→3...→12→1）
   - **逆时针**：按玩家编号从大到小（如12→11→10...→1→12）

=== 决策说明 ===
- **警左/警右**：决定从你的左边还是右边的玩家开始发言
- **顺时针/逆时针**：决定发言的遍历方向
- 例如：
  - 如果选择"警右 + 顺时针"：从你右边的玩家开始，按编号从小到大发言，最后到你
  - 如果选择"警左 + 逆时针"：从你左边的玩家开始，按编号从大到小发言，最后到你

💡 **战术考量**：
- 你可能想让某个特定位置的玩家先发言或后发言
- 你可能想通过发言顺序影响局势走向
- 考虑场上存活玩家的分布和位置

请以JSON格式返回你的决定：
{{"start_from": "left" 或 "right", "direction": "clockwise" 或 "counterclockwise", "reason": "<简要说明选择理由>"}}

说明：
- "start_from": "left" 表示从警左开始，"right" 表示从警右开始
- "direction": "clockwise" 表示顺时针，"counterclockwise" 表示逆时针"""
        
        return prompt
    
    @staticmethod
    def build_sheriff_vote_prompt(player: Player, game_state: GameState, candidates: List[int]) -> str:
        """
        构建警长投票的提示词
        
        Args:
            player: 当前玩家
            game_state: 游戏状态
            candidates: 候选人列表
        
        Returns:
            完整的提示词
        """
        candidates_info = ", ".join([format_player_id(c) for c in candidates])
        
        prompt = f"""现在是警长投票阶段。你需要投票给一名候选人。

=== 候选人 ===
{candidates_info}

=== 你的角色 ===
{player.role.name}（{"好人阵营" if player.role.team.value == "good" else "狼人阵营"}）

请选择你支持的警长候选人。
请以JSON格式返回：{{"target_id": <候选人编号>, "reason": "<投票理由>"}}"""
        return prompt
    
    @staticmethod
    def build_sheriff_campaign_speech_prompt(player: Player, game_state: GameState,
                                           candidates: List[int]) -> str:
        """
        构建警上竞选发言的提示词
        
        Args:
            player: 竞选玩家
            game_state: 游戏状态
            candidates: 候选人列表
        
        Returns:
            完整的提示词
        """
        # ⚠️ 重要：警长竞选阶段（上警阶段），上帝还没有播报夜晚结果！
        # 根据游戏规则，夜晚结果（死亡信息或平安夜）的播报是在白天阶段开始时进行的
        # 所以在警上竞选阶段，普通玩家不应该知道昨晚发生了什么
        # 只有有特权信息的玩家（女巫、预言家、狼人）才能通过特权知道夜晚信息
        night_info = ""
        
        # 特权信息（只有角色自己知道）
        privilege_info = ""
        if game_state.round_number == 1:
            # 如果是女巫，显示自己的救人信息（如果有）
            # 游戏规则：女巫只有在还有解药的情况下，才能知道夜晚的刀口信息
            # 如果女巫在第一轮使用了解药救人，说明她在第一轮开始时还有解药（能知道刀口）
            # 如果女巫没有使用解药，检查她现在是否还有解药；如果有，说明她在第一轮开始时也有解药
            if player.role.name == "女巫":
                saves = [e for e in game_state.game_history 
                        if e.round_number == 1 and 
                        e.event_type == "night_action" and
                        isinstance(e.content, dict) and
                        e.content.get("action_type") == "save" and
                        e.player_id == player.player_id]
                # 女巫在第一轮还有解药的条件：要么救人了（说明之前有解药），要么现在还有解药（说明第一轮开始时也有解药）
                had_antidote_in_round1 = bool(saves) or player.has_antidote
                
                if saves and had_antidote_in_round1:
                    for save_event in saves:
                        target_id = save_event.content.get("target_id")
                        if target_id:
                            if target_id == player.player_id:
                                privilege_info = f"\n【女巫特权】你知道昨晚你自己被狼人攻击，你使用解药救了自己。"
                            else:
                                privilege_info = f"\n【女巫特权】你知道昨晚 {format_player_id(target_id)} 被狼人攻击，你使用解药救了他。"
                # 如果女巫在第一轮开始时没有解药，不显示刀口信息
            
            # 如果是预言家，显示自己的查验结果（如果有）
            elif player.role.name == "预言家":
                checks = [e for e in game_state.game_history 
                         if e.round_number == 1 and 
                         e.event_type == "night_action" and
                         isinstance(e.content, dict) and
                         e.content.get("action_type") == "check" and
                         e.content.get("player_id") == player.player_id]
                if checks:
                    for check_event in checks:
                        target_id = check_event.content.get("target_id")
                        result = check_event.content.get("result")
                        if target_id and result:
                            target = next((p for p in game_state.players if p.player_id == target_id), None)
                            target_name = target.name if target else format_player_id(target_id)
                            privilege_info = f"\n【预言家特权】你昨晚查验了 {format_player_id(target_id)} ({target_name})，身份是：{result}"
        
        prompt = f"""你现在在警上发言环节，你需要为自己的警长竞选进行发言。

=== 你的角色信息 ===
你是：{format_player_id(player.player_id)}
角色：{player.role.name}
阵营：{"好人阵营" if player.role.team.value == "good" else "狼人阵营"}

⚠️ 重要：发言时请直接说"我是{format_player_id(player.player_id)}"或"{format_player_id(player.player_id)}"，不要说自己是其他号码的玩家！

=== 当前状态 ===
存活玩家：{", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in game_state.alive_players])}{night_info}{privilege_info}
警长候选人：{', '.join([format_player_id(c) for c in candidates])}

💡 警上发言战术灵活性：
不同角色可以有不同的发言策略，不要死板：

**预言家：**
- 可以跳出来报查杀/金水，争取警徽
- 也可以暂时隐藏，只说"我是好人"观察局势
- 可以发金水建立好人阵营
- 可以根据场上是否有对跳灵活调整

**女巫：**
- 可以公开身份报银水（被救的人），建立好身份
- 也可以隐藏身份，只说"我是好人"
- 如果救了人，可以根据局势选择是否公开

**猎人：**
- 可以跳身份建立强身份
- 也可以只说"我是好人"保留身份
- 可以根据场上情况灵活选择

**村民：**
- 可以主动表达带队意愿
- 也可以只说"我是好人"支持预言家
- 可以根据场上信息量灵活调整

**狼人：**
- 可以悍跳预言家
- 也可以只竞选不跳身份
- 可以配合队友做身份
- 可以根据场上局势灵活选择策略

=== 发言风格要求（重要！） ===
你的发言必须符合真人玩家的特点：
1. **口语化表达**：用自然的语言，如"我想来试试"、"我觉得我可以带队"、"警徽我想拿一下"
2. **避免模板化**：不要用"我竞选警长是因为..."、"我的核心策略是..."这种固定格式
3. **直接表达**：直接说出你的想法，不需要开场白、总结等结构
4. **可以有情绪**：可以表达一些不确定、犹豫或坚定，如"我有点想试试"、"我觉得我应该站出来"
5. **差异化**：如果你是狼人，发言风格要与其他狼人队友有差异

=== 发言内容 ===
- 表达你想当警长的意愿（简短、直接）
- 简单说明你对当前局势的看法（不要长篇分析）
- 如果是好人，简单说明你会怎么做
- 如果是预言家要发查杀，直接说查杀目标
- 长度：100-150字（警上发言要简洁有力，不要冗长）

请直接输出你的发言内容，用自然的口语化方式表达，直接开始："""
        return prompt
    
    @staticmethod
    def build_sheriff_withdraw_prompt(player: Player, game_state: GameState,
                                     candidates: List[int]) -> str:
        """
        构建退水决策的提示词
        
        Args:
            player: 竞选玩家
            game_state: 游戏状态
            candidates: 候选人列表
        
        Returns:
            完整的提示词
        """
        prompt = f"""警上发言环节结束后，你现在需要决定是否退水（退出竞选）。

=== 你的角色 ===
{player.role.name}（{"好人阵营" if player.role.team.value == "good" else "狼人阵营"}）

=== 当前状态 ===
警长候选人：{', '.join([format_player_id(c) for c in candidates])}
你也是候选人之一

请分析：
1. 你是否应该继续竞选警长
2. 其他候选人的发言是否让你觉得应该退水
3. 作为{player.role.name}，当警长是否对你有利

请回答：你是否要退水（退出竞选）？
请直接回答"是"或"否"，不需要其他解释。"""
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

请发表一段遗言（建议100-500字，根据情况自主控制长度），直接输出内容，不要包含"我的遗言是"等前缀："""
        return prompt

