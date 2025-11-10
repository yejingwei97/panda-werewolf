"""
女巫 Prompt 构建器
"""
from typing import Optional, List, Dict
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState
from .common_prompts import format_player_id, build_role_strategy_text


class WitchPrompts:
    """女巫 Prompt 构建器"""
    
    @staticmethod
    def build_action_prompt(player: Player, game_state: GameState,
                           attacked_target_id: Optional[int],
                           has_antidote: bool, has_poison: bool,
                           can_save_self: bool = True) -> str:
        """
        构建女巫行动的提示词
        
        Args:
            player: 女巫玩家
            game_state: 游戏状态
            attacked_target_id: 狼人攻击的目标（如果知道）
            has_antidote: 是否还有解药
            has_poison: 是否还有毒药
            can_save_self: 是否可以自救（首夜可以，之后不可）
        
        Returns:
            完整的提示词
        """
        attacked_info = ""
        save_self_info = ""
        
        # 游戏规则：女巫只有在还有解药的情况下，才能知道夜晚的刀口信息
        if attacked_target_id and has_antidote:
            attacked_player = next((p for p in game_state.players 
                                  if p.player_id == attacked_target_id), None)
            if attacked_player:
                is_self = (attacked_target_id == player.player_id)
                attacked_info = f"\n今晚狼人攻击了：{format_player_id(attacked_target_id)} ({attacked_player.name})"
                
                # 如果被攻击的是自己，根据can_save_self给出提示
                if is_self:
                    if can_save_self:
                        save_self_info = "\n✅ 今晚狼人攻击了你！你可以使用解药自救（首夜可以自救）"
                    else:
                        save_self_info = "\n⚠️ 今晚狼人攻击了你！但你已经无法自救（首夜之后不可自救）"
        elif not has_antidote:
            attacked_info = "\n⚠️ 注意：你已经没有解药，无法得知今晚的刀口信息。"
        
        prompt = f"""你是女巫，现在是夜晚阶段。

{build_role_strategy_text(player, game_state)}

=== 当前状态 ===
轮次：第 {game_state.round_number} 轮
存活玩家：{", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in game_state.alive_players if p.player_id != player.player_id])}
{attacked_info}{save_self_info}

=== 你的药水状态 ===
解药：{"有" if has_antidote else "已使用"}
毒药：{"有" if has_poison else "已使用"}

=== 游戏规则 ===
- 解药可以救被狼人攻击的玩家（只能使用一次）
- 毒药可以毒死一名玩家（只能使用一次）
- 每晚只能使用一瓶药水
- ⚠️ 重要：首夜被刀可自救，之后不可自救

💭 女巫战术思考：
女巫是强神，如何用药需要战术考量：

**解药使用策略思考：**
- 首夜救人：救人的收益和风险是什么？不救的收益和风险是什么？
- 自刀不救：如何判断是否是自刀？不救的风险是什么？
- 保守策略：如果局势不明，保留解药到关键时刻的利弊是什么？
- 主动暴露：救人后公开身份还是隐藏身份？各自的利弊是什么？

**毒药使用策略思考：**
- 确定狼人再毒：毒药很珍贵，如何判断目标的可疑程度？
- 灵活出击：如果场上狼人明显，主动出击的利弊是什么？
- 毒药配合：如何与预言家、警长配合，集中火力？
- 保留策略：如果局势不明，保留毒药观察的利弊是什么？

**不用药策略思考：**
- 如果被攻击的人不值得救，不救的利弊是什么？
- 如果局势不明，保留药水到关键时刻的利弊是什么？
- 当前轮次和场上存活人数，如何影响你的决策？

请分析局势，思考你的行动选择。

请以JSON格式返回：
{{"action_type": "save"或"poison"或"none", "target_id": <玩家编号（如果选择save或poison）>, "reason": "<行动理由，说明战术考量>"}}"""
        return prompt
    
    @staticmethod
    def get_thinking_guide() -> str:
        """获取女巫思考引导模板（用于 prompt 中的思考引导）"""
        return (
            "\n💭 作为女巫，你可以思考：\n"
            "- 解药和毒药的使用时机：当前局势下，救人还是留药更有利？\n"
            "- 被攻击的目标是谁？救或不救的后果分别是什么？\n"
            "- 毒药的使用：如何判断目标的可疑程度？误毒的风险有多大？\n"
            "- 平安夜时，如何在不暴露身份的前提下传递有用信息？\n"
        )
    
    @staticmethod
    def get_thinking_dimensions() -> str:
        """获取女巫思考维度模板"""
        return (
            "\n💭 思考维度：\n"
            "- 使用药水的时机：当前局势下，救人/毒人的收益和风险分别是什么？\n"
            "- 如何在不暴露身份的前提下，传递有用信息？\n"
        )
    
    @staticmethod
    def get_basic_strategy() -> str:
        """获取女巫基础/进阶策略模板"""
        return (
            "\n💡 女巫基础玩法：\n"
            "- 一瓶解药一瓶毒药，一晚只能用一瓶\n"
            "- 解药优先救强神与关键身位，毒药用于解决深水或关键狼人\n"
            "\n🔧 进阶思路：\n"
            "- 若预感自己会被刀，可考虑解药留存，但需权衡胜负线\n"
            "- 平安夜刀口信息不要轻易外露；必要时通过话术暗示而非直给\n"
            "- 毒前先过白天票型与信息闭环，避免误毒强神\n"
        )
    
    @staticmethod
    def get_pitfalls() -> str:
        """获取女巫常见误区与反例"""
        return (
            "\n🚫 女巫常见误区与反例：\n"
            "- 误区：无依据乱毒 → 反例：'昨晚不毒，等白天票型闭环再决定'\n"
            "- 误区：平安夜显性外露刀口 → 反例：'仅提示平安夜，不直给具体刀口信息'\n"
        )
    
    @staticmethod
    def get_advanced_strategy(player: Player, game_state: GameState) -> str:
        """获取女巫深度策略（v2.0 框架）"""
        round_num = game_state.round_number
        has_antidote = player.has_antidote
        has_poison = player.has_poison
        
        drug_status = f"解药：{'有' if has_antidote else '已用'}，毒药：{'有' if has_poison else '已用'}"
        
        return f"""
## 🧪 女巫深度策略

### 当前状态
{drug_status}

### 思维深度

**用药心理学**：
- **狼人首夜心理**：他们可能刀预言家（高风险高收益）还是刀民（稳妥）？
- **救还是不救**：他们猜我会救吗？他们在赌心理吗？
- **自刀识别**：如果刀口太过"巧合"（比如刚好是某人的对手），可能是自刀

**身份暴露度管理**：
- **完全隐藏**：不救不毒，保留战术灵活性
- **暗示身份**：说"我对昨晚有些想法"，让好人猜测
- **明确身份**：直接跳明，带队推进

**毒药时机选择**：
- **等明确目标**：确定是狼再毒（稳妥但可能太晚）
- **主动出击**：基于逻辑毒可疑玩家（激进但可能带节奏）
- **关键时刻**：后期精确用毒可以逆转局势

### 语言技巧

**隐藏身份时**：
```
"我暂时看不清这个局，但我觉得X玩家的发言有些做作"
"昨晚的情况我需要再观察一轮"
```

**暗示身份时**：
```
"对于昨晚的刀口，我有些不同的想法..."
"我知道一些你们不知道的信息，但现在不方便说"
```

**明确行动时**：
```
"我是女巫，我昨晚救了X号（或没救）"
"我今晚会开毒，目标在A和B之间，看他们这轮的表水"
```

### 关键决策点

**首夜是否救人**：
- ✅ 救：保护关键玩家，体现价值
- ✅ 不救：保留解药到关键时刻，可能首夜是自刀
- 决策依据：刀口是谁？是否可疑？场上局势？

**是否自救**（首夜被刀）：
- ✅ 自救：保留女巫，后期价值大
- ❌ 不自救：让狼人误以为女巫不在或已出局（极少使用）

**毒药目标选择**：
- 优先毒确定的狼人
- 其次毒高度可疑的玩家
- 考虑毒掉关键的煽动位/深水位

**何时暴露身份**：
- 有把握带队时
- 需要验证信息时
- 银水需要公开时
- 预感自己要出局前
"""
    
    @staticmethod
    def build_historical_privilege_info(player: Player, game_state: GameState, round_num: int) -> List[str]:
        """
        构建女巫在历史轮次中的特权信息（动态部分）
        
        Args:
            player: 女巫玩家
            game_state: 游戏状态
            round_num: 轮次编号
        
        Returns:
            特权信息列表（每项是一个字符串）
        """
        privilege_info = []
        
        # 女巫使用药水的信息（只有女巫自己知道）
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
                        privilege_info.append(f"【女巫特权】你知道昨晚你自己被狼人攻击，你使用解药救了自己")
                    else:
                        privilege_info.append(f"【女巫特权】你知道昨晚 {format_player_id(target_id)} ({target_name}) 被狼人攻击，你使用解药救了他")
                elif action_type == "poison":
                    privilege_info.append(f"【女巫特权】你使用毒药毒了 {format_player_id(target_id)} ({target_name})")
        
        return privilege_info
    
    @staticmethod
    def build_night_privilege_info(player: Player, game_state: GameState, night_actions: List[Dict], saved_ids: set) -> List[str]:
        """
        构建女巫在夜晚的特权信息（动态部分）
        
        Args:
            player: 女巫玩家
            game_state: 游戏状态
            night_actions: 夜晚行动列表
            saved_ids: 被救的玩家ID集合
        
        Returns:
            特权信息列表（每项是一个字符串）
        """
        privilege_info = []
        
        # 对于狼人攻击：
        # - 如果是平安夜（被救），只有女巫和狼人知道被攻击的是谁
        # - 游戏规则：女巫只有在还有解药的情况下，才能知道夜晚的刀口信息
        for action in night_actions:
            if action.get("action_type") == "attack":
                target_id = action.get("target_id")
                # 检查是否是当前玩家自己被攻击
                is_self_attacked = target_id == player.player_id
                
                # 游戏规则：玩家不应该知道自己被攻击了，即使被救了
                # 只有女巫救自己时，女巫才知道自己被攻击了
                # 对于其他玩家，即使自己被攻击但被救了，也不应该知道
                
                # 如果是平安夜（被救），只有女巫知道被攻击的是谁
                if player.role.name == "女巫":
                    # 游戏规则：女巫只有在还有解药的情况下，才能知道夜晚的刀口信息
                    # 检查女巫在那一轮开始时是否还有解药：
                    # 1. 如果女巫在那一轮使用了解药救人，说明她在那一轮开始时还有解药（能知道刀口）
                    # 2. 如果女巫没有使用解药，检查她现在是否还有解药；如果有，说明她在那一轮开始时也有解药
                    saved_by_witch = target_id in saved_ids and any(
                        action.get("player_id") == player.player_id 
                        for action in night_actions
                        if action.get("action_type") == "save" and action.get("target_id") == target_id
                    )
                    # 女巫在那一轮还有解药的条件：要么救人了（说明之前有解药），要么现在还有解药（说明那一轮开始时也有解药）
                    had_antidote_in_that_round = saved_by_witch or player.has_antidote
                    
                    if had_antidote_in_that_round:
                        if target_id == player.player_id:
                            privilege_info.append(f"- 【女巫特权】你知道昨晚你自己被狼人攻击，你使用解药救了自己。")
                        elif saved_by_witch:
                            privilege_info.append(f"- 【女巫特权】你知道昨晚 {format_player_id(target_id)} 被狼人攻击，你使用解药救了他。")
                        else:
                            # 女巫还有解药，但没有救，说明她知道了攻击目标但没有选择救
                            privilege_info.append(f"- 【女巫特权】你知道昨晚 {format_player_id(target_id)} 被狼人攻击（但你选择不救）。")
                    # 如果女巫在那一轮开始时没有解药，不显示刀口信息
        
        return privilege_info

