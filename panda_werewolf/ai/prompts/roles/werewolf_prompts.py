"""
狼人 Prompt 构建器
"""
from typing import List, Dict, Any, Optional
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState
from .common_prompts import format_player_id, build_role_strategy_text
from .role_knowledge import RolePromptKnowledge


class WerewolfPrompts:
    """狼人 Prompt 构建器"""
    
    @staticmethod
    def _build_werewolf_win_condition_hint(game_state: GameState, for_discussion: bool = False) -> str:
        """
        构建狼人胜利条件提示（提取的公共方法）
        
        Args:
            game_state: 游戏状态
            for_discussion: 是否用于讨论阶段（True）还是投票阶段（False）
        
        Returns:
            胜利条件提示文本
        """
        alive_werewolves = len([p for p in game_state.alive_players if p.role.team.value == "evil"])
        alive_good = len([p for p in game_state.alive_players if p.role.team.value == "good"])
        total_alive = len(game_state.alive_players)
        
        if alive_werewolves >= alive_good:
            # 构建可攻击的好人玩家列表
            good_targets = [format_player_id(p.player_id) for p in game_state.alive_players 
                           if p.role.team.value == "good"]
            good_targets_str = "、".join(good_targets) if good_targets else "无"
            
            if for_discussion:
                # 讨论阶段的提示（更简洁）
                return f"""

🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥

当前存活情况：
- 存活总人数：{total_alive}人
- 狼人数量：{alive_werewolves}人  
- 好人数量：{alive_good}人

**可攻击的好人目标**：{good_targets_str}

是否满足：好人数量 = 狼人数量 + 1
这意味着只要今晚刀掉任何一个好人，就能使狼人数量 == 好人数量，狼人阵营会立即获胜！
如果满足：立即停止战术分析，立即行动。如果你还在战术分析，说明你没有理解当前情况！直接说"刀X号，直接获胜"即可！

🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥

"""
            else:
                # 投票阶段的提示（更详细）
                return f"""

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
            return f"""
⚠️ **关键局势提示**：
当前存活情况：
- 存活总人数：{total_alive}人
- 狼人数量：{alive_werewolves}人
- 好人数量：{alive_good}人

**关键局势**：如果今晚刀掉1个好人，明天狼人数量就会等于好人数量，狼人将获胜！
这是非常关键的一夜，建议优先考虑刀掉关键好人玩家。
"""
        else:
            return f"""
当前存活情况：
- 存活总人数：{total_alive}人
- 狼人数量：{alive_werewolves}人
- 好人数量：{alive_good}人

**胜利条件**：当狼人数量 >= 好人数量时，狼人阵营立即获胜。
当前你们还需要淘汰 {alive_good - alive_werewolves} 个好人才能获胜。
"""
    
    @staticmethod
    def build_discussion_prompt(player: Player, game_state: GameState,
                               previous_discussions: List[Dict] = None,
                               discussion_order: int = 1,
                               total_werewolves: int = 1) -> str:
        """
        构建狼人讨论的提示词
        
        Args:
            player: 狼人玩家
            game_state: 游戏状态
            previous_discussions: 前面狼人的讨论结果
            discussion_order: 当前狼人的发言顺序（1表示第一个，2表示第二个）
            total_werewolves: 狼人总数
        
        Returns:
            完整的提示词
        """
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
        
        # 胜利条件提示
        alive_werewolves = len([p for p in game_state.alive_players if p.role.team.value == "evil"])
        win_condition_hint = WerewolfPrompts._build_werewolf_win_condition_hint(game_state, for_discussion=True)
        is_win_condition_met = alive_werewolves >= len([p for p in game_state.alive_players if p.role.team.value == "good"])
        
        prompt = f"""你是狼人，现在是夜晚阶段，你们狼人团队需要讨论今晚的攻击目标。

{build_role_strategy_text(player, game_state)}

=== 当前状态 ===
轮次：第 {game_state.round_number} 轮
你的队友：{teammates_info if teammates_info else "无（只剩你一个狼人）"}
存活玩家（可攻击目标）：{", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in game_state.alive_players if p.player_id != player.player_id])}，或者你自己（{format_player_id(player.player_id)}，如果选择自刀战术）

{win_condition_hint}

=== 本局游戏配置 ===
{len(game_state.players)}人局
{role_config_text}

{available_info}

{discussion_text}

=== 讨论要求 ===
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

{f"**⚠️⚠️⚠️ 注意：如果胜利条件已满足（狼人数量 >= 好人数量），直接说'刀X号，直接获胜'即可，不需要战术分析！**" if is_win_condition_met else ""}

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
    
    @staticmethod
    def build_attack_prompt(player: Player, game_state: GameState) -> str:
        """
        构建狼人攻击的提示词（独立决策，不基于讨论）
        
        Args:
            player: 狼人玩家
            game_state: 游戏状态
        
        Returns:
            完整的提示词
        """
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
        
        return prompt
    
    @staticmethod
    def build_final_vote_prompt(player: Player, game_state: GameState,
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
        
        # 胜利条件提示（使用公共方法）
        win_condition_hint = WerewolfPrompts._build_werewolf_win_condition_hint(game_state, for_discussion=False)
        
        # ⚠️ 重要：先注入固定信息（角色知识），再添加动态信息
        # 固定信息：角色知识（包含团队协作规则）
        role_knowledge = RolePromptKnowledge.get_role_knowledge(player.role.name)
        role_strategy = build_role_strategy_text(player, game_state)
        
        prompt = f"""{role_knowledge}

{role_strategy}

=== 当前状态（动态信息）===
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

**请参考上面的角色知识中的"团队协作规则"部分**，确保：
1. **讨论共识优先**：如果讨论中大多数狼人都建议攻击同一个目标，必须投票给这个目标
2. **投票与讨论一致**：不要出现在讨论中说攻击A但投票给B的情况
3. **自刀限制**：只有在讨论中明确表达自刀意图，且没有其他狼人形成攻击其他目标的共识时，才能自刀

=== 投票要求 ===
基于刚才的团队讨论，做出你的最终投票决策：
1. **⚠️ 最高优先级**：讨论共识（如果大多数狼人都建议攻击同一个目标，**必须投票给这个目标！**）
2. **次选**：你在讨论中建议的目标（仅在无明确共识时）
3. **保持逻辑一致**：你的投票必须与讨论内容一致

请以JSON格式返回：{{"target_id": <玩家编号（可以是自己，如果选择自刀战术）>, "reason": "<选择理由，说明为什么选择这个目标（如果是自刀，必须说明自刀的战术目的）>"}}"""
        
        return prompt
    
    @staticmethod
    def build_speech_strategy_hint(player: Player, game_state: GameState,
                                  current_round_speeches: List[Dict] = None,
                                  speech_order: int = 1) -> str:
        """
        构建狼人发言策略提示（用于发言prompt中）
        """
        # 检查是否有好人跳了预言家
        prophet_claims = []
        # 检查警上发言
        for event in game_state.game_history:
            if event.event_type == "sheriff_speech" and event.round_number == game_state.round_number:
                speech = event.content if isinstance(event.content, str) else ""
                if "预言家" in speech and ("我是预言家" in speech or "我查" in speech):
                    prophet_claims.append({
                        "player_id": event.player_id,
                        "where": "警上",
                        "speech": speech[:100]
                    })
        
        # 检查本轮白天发言
        if current_round_speeches:
            for sp in current_round_speeches:
                if sp.get("order", 999) < speech_order:
                    speech = sp.get("speech", "")
                    if "预言家" in speech and ("我是预言家" in speech or "我查" in speech):
                        prophet_claims.append({
                            "player_id": sp.get("player_id"),
                            "where": "白天",
                            "speech": speech[:100]
                        })
        
        # 根据player_id的模运算分配不同策略风格（引导式）
        strategy_type = player.player_id % 4
        if strategy_type == 0:
            werewolf_strategy_hint = "\n💭 你可以考虑倒钩策略：与好人站边，表现得像一个理性分析的好人。思考：如何通过支持好人来获取信任？"
        elif strategy_type == 1:
            werewolf_strategy_hint = "\n💭 你可以考虑冲锋策略：直接攻击好人阵营，推动抗推目标。思考：如何通过攻击来制造混乱？"
        elif strategy_type == 2:
            werewolf_strategy_hint = "\n💭 你可以考虑划水策略：尽量不引起注意，发言简短、中立。思考：如何在不暴露的前提下，为团队做贡献？"
        else:
            werewolf_strategy_hint = "\n💭 你可以考虑搅混水策略：通过质疑、转移话题来制造混乱。思考：如何让好人难以理清逻辑？"
        
        # 如果场上已经有人跳预言家，提供思考框架
        if prophet_claims:
            werewolf_strategy_hint += "\n\n💭 **场上已有人跳预言家，你需要深度思考**：\n"
            for claim in prophet_claims:
                werewolf_strategy_hint += f"- {format_player_id(claim['player_id'])} 在{claim['where']}跳了预言家\n"
                werewolf_strategy_hint += f"  发言内容：{claim['speech']}...\n\n"
            
            werewolf_strategy_hint += "**思考维度**：\n"
            werewolf_strategy_hint += "- 预言家能验证身份，是好人核心。如果他是真的，放任他带队会如何影响狼人胜率？\n"
            werewolf_strategy_hint += "- 你知道队友是谁，可以验证他的验人结果是否准确。这对判断他的真假有什么帮助？\n\n"
            
            werewolf_strategy_hint += "**你可以考虑的策略**：\n"
            werewolf_strategy_hint += "- 对跳：压制他，但风险是什么？收益是什么？\n"
            werewolf_strategy_hint += "- 倒钩：支持他，但真预继续查人怎么办？\n"
            werewolf_strategy_hint += "- 质疑：制造混乱，如何质疑才能有效？\n"
            werewolf_strategy_hint += "- 观望：等待队友或时机，什么时候是合适的时机？\n"
            werewolf_strategy_hint += "- 其他创造性策略：还有什么方式可以应对？\n\n"
            
            werewolf_strategy_hint += "**综合分析**：\n"
            werewolf_strategy_hint += "综合考虑轮次、队友数量、发言位置、场上形势，此时此刻，什么选择最有利于狼人胜利？\n\n"
        
        # 引导差异化思考
        werewolf_strategy_hint += "\n💭 思考：你的发言风格如何与其他狼人队友形成差异？如何避免被识别出团队特征？"
        
        # 关于刀口信息的思考引导
        werewolf_strategy_hint += "\n\n💭 **关于刀口信息的思考**：\n"
        werewolf_strategy_hint += "- 你作为狼人，知道所有攻击信息（包括被攻击的玩家是谁，是否被救等）\n"
        werewolf_strategy_hint += "- 但如果你在发言中提到这些信息（如\"X号被攻击\"、\"X号被刀\"等），会暴露你的狼人身份\n"
        werewolf_strategy_hint += "- 思考：什么情况下透露刀口信息是战术需要？什么情况下会暴露身份？\n"
        werewolf_strategy_hint += "- 在平安夜情况下，只有狼人和女巫知道具体刀口。如果你提到刀口信息，会如何暴露身份？\n"
        
        return werewolf_strategy_hint
    
    @staticmethod
    def get_thinking_guide() -> str:
        """获取狼人思考引导模板（用于 prompt 中的思考引导）"""
        return (
            "\n💭 作为狼人，你可以思考：\n"
            "- 如何隐藏身份，同时推进狼人阵营的胜利？\n"
            "- 与队友如何配合？是否需要差异化策略？\n"
            "- 如何利用发言和投票，制造有利于狼人的局面？\n"
            "- 当前轮次和存活人数，距离胜利还有多远？如何规划最短路径？\n"
        )
    
    @staticmethod
    def get_thinking_dimensions() -> str:
        """获取狼人思考维度模板"""
        return (
            "\n💭 思考维度：\n"
            "- 如何避免在发言中泄露只有狼人知道的信息（如刀口）？\n"
            "- 如何与队友差异化配合，避免被识别出团队特征？\n"
        )
    
    @staticmethod
    def get_basic_strategy() -> str:
        """获取狼人基础/进阶策略模板"""
        return (
            "\n💡 狼人基础玩法：\n"
            "- 夜晚协同讨论与投票，白天隐藏阵营\n"
            "- 常见风格：倒钩、冲锋、划水、搅混水，队内差异化配合\n"
            "\n⚠️ **团队协作核心规则**：\n"
            "- **讨论共识优先**：如果讨论中大多数狼人（≥50%）都建议攻击同一个目标，最终投票必须投票给这个目标！\n"
            "- **投票与讨论一致**：不要出现在讨论中说攻击A但投票给B的情况\n"
            "- **自刀限制**：只有在讨论中明确表达自刀意图，且没有其他狼人形成攻击其他目标的共识时，才能自刀\n"
            "- **团队决策**：即使自己建议了其他目标，如果有明确共识，必须跟随共识，不要破坏团队决策\n"
            "\n🔧 进阶思路：\n"
            "- 刀口与发言分离，避免信息泄露；必要时用战术话术包装\n"
            "- 利用票型制造伪共识或拆穿假共识\n"
            "- 关键夜晚围绕胜负线做'最短路径'选择，不贪心\n"
        )
    
    @staticmethod
    def get_pitfalls() -> str:
        """获取狼人常见误区与反例"""
        return (
            "\n🚫 狼人常见误区与反例：\n"
            "- 误区：平安夜泄露刀口 → 反例：'只说平安夜，不提具体被刀人'\n"
            "- 误区：队内发言同质化 → 反例：'与队友风格差异化：我走倒钩/他走冲锋'\n"
            "- 误区：讨论与投票不一致 → 反例：'讨论中3个队友都建议攻击6号，我必须投票给6号，不能投票给自己建议的9号'\n"
            "- 误区：自刀与讨论矛盾 → 反例：'讨论中大多数队友建议攻击好人目标，我必须跟随共识，不能自刀'\n"
        )
    
    @staticmethod
    def get_advanced_strategy(player: Player, game_state: GameState) -> str:
        """获取普通狼人深度策略（v2.0 框架）"""
        teammates = [p for p in game_state.alive_players 
                    if p.role.team.value == "evil" and p.player_id != player.player_id]
        has_wolf_king = any(p.role.name == "狼王" for p in teammates)
        
        return f"""
## 🐺 普通狼人深度策略

### 当前状态
队友数量：{len(teammates)}人
是否有狼王：{"是" if has_wolf_king else "否"}

### 思维深度

**角色定位**：
- 如果有狼王：你可以选择冲锋/倒钩/深水，配合狼王
- 如果没有狼王：你需要更谨慎，避免不必要的暴露

**战术选择**：
1. **冲锋狼**：
   - 直接质疑好人、煽动情绪、带节奏
   - 风险高但可能推动局势
   - 适合：己方劣势需要强行扳回

2. **倒钩狼**：
   - 站好人边，假装帮助好人分析
   - 关键时刻投出背刺一票
   - 适合：己方优势需要稳住

3. **深水狼**：
   - 低调发言，不引起注意
   - 作为最后的底牌
   - 适合：队友已暴露，你需要隐藏

**团队配合**：
- 不要所有狼都站一边（太明显）
- 注意队友的信号（发言中的暗示）
- 关键时刻统一投票（制造票型）

### 语言技巧

**冲锋话术**：
```
"我觉得这个预言家有很大问题"
"他的逻辑明显说不通，为什么大家都不质疑？"
"我强烈建议今天出X号"
```

**倒钩话术**：
```
"我站边真预言家，但我必须理性分析每个人"
"虽然X号是查杀，但我们要看他的辩解"
"我觉得Y号（队友）的发言确实可疑，但我们不能一轮就定性"
```

**深水话术**：
```
"我再听一轮，目前我还看不清"
"两边都有道理，我需要更多信息"
"我暂时不表态，等局势更明朗"
```

### 关键决策点

**何时自爆**：
- 局势崩盘无法挽回时
- 为了打断节奏保护队友时
- 时间紧迫需要立即进入夜晚时
- ⚠️ 注意：自爆意味着放弃，慎重选择

**如何配合队友**：
- 队友冲锋时：你可以"理性分析"给他背书
- 队友受压时：适度洗白，但不要太明显
- 队友暴露时：考虑切割还是全力保护

**票型设计**：
- 避免集体站队：分散票源
- 关键票集中：最后关头统一行动
- 灵活调整：根据场上票数随机应变

**信息管理**：
- 制造合理怀疑对象
- 混淆视听但不过度
- 关键信息时刻保持沉默或误导
"""
    
    @staticmethod
    def build_historical_privilege_info(player: Player, game_state: GameState, round_num: int) -> List[str]:
        """
        构建狼人在历史轮次中的特权信息（动态部分）
        
        Args:
            player: 狼人玩家
            game_state: 游戏状态
            round_num: 轮次编号
        
        Returns:
            特权信息列表（每项是一个字符串）
        """
        privilege_info = []
        
        # 4.3.1 狼人队友信息（只在第一轮显示一次，或者队友状态变化时显示）
        if round_num == 1:
            werewolf_teammates = [p for p in game_state.players 
                                if p.role.team.value == "evil" and 
                                p.player_id != player.player_id and
                                p.alive]
            if werewolf_teammates:
                teammates_str = ", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in werewolf_teammates])
                privilege_info.append(f"【狼人特权】你的狼人队友：{teammates_str}")
            else:
                # 即使队友都死了，也要提醒玩家知道曾经有队友
                dead_teammates = [p for p in game_state.players 
                                 if p.role.team.value == "evil" and 
                                 p.player_id != player.player_id and
                                 not p.alive]
                if dead_teammates:
                    teammates_str = ", ".join([f"{format_player_id(p.player_id)} ({p.name}) - 已死亡" for p in dead_teammates])
                    privilege_info.append(f"【狼人特权】你的狼人队友（已死亡）：{teammates_str}")
        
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
                        privilege_info.append(f"【狼人特权】你们那一晚攻击了 {format_player_id(target_id)} ({target_name})，但被女巫使用解药救了（平安夜）。")
                    else:
                        privilege_info.append(f"【狼人特权】你们那一晚攻击了 {format_player_id(target_id)} ({target_name})，该玩家死亡。")
        
        return privilege_info
    
    @staticmethod
    def build_night_privilege_info(player: Player, game_state: GameState, night_actions: List[Dict], saved_ids: set, has_deaths: bool) -> List[str]:
        """
        构建狼人在夜晚的特权信息（动态部分）
        
        Args:
            player: 狼人玩家
            game_state: 游戏状态
            night_actions: 夜晚行动列表
            saved_ids: 被救的玩家ID集合
            has_deaths: 是否有死亡
        
        Returns:
            特权信息列表（每项是一个字符串）
        """
        privilege_info = []
        
        # 狼人特权：狼人知道所有攻击信息（包括被救的情况）
        for action in night_actions:
            if action.get("action_type") == "attack":
                target_id = action.get("target_id")
                if target_id in saved_ids:
                    privilege_info.append(f"- 【狼人特权】你们昨晚攻击了 {format_player_id(target_id)}，但被女巫使用解药救了（平安夜）。")
                else:
                    privilege_info.append(f"- 【狼人特权】你们昨晚攻击了 {format_player_id(target_id)}，该玩家死亡。")
        
        return privilege_info

