"""
预言家 Prompt 构建器
"""
from typing import List, Dict, Any, Optional
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState
from .common_prompts import format_player_id, build_role_strategy_text
from ..core.base_rules import PromptAnalyzer


class ProphetPrompts:
    """预言家 Prompt 构建器"""
    
    @staticmethod
    def build_check_prompt(player: Player, game_state: GameState) -> str:
        """
        构建预言家查验的提示词
        
        Args:
            player: 预言家玩家
            game_state: 游戏状态
        
        Returns:
            完整的提示词
        """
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

💭 预言家查验战术思考：
预言家查验是核心能力，查验目标的选择需要战术考量：

**查验策略思考：**
- 如果白天发言有可疑的，查验验证的收益是什么？
- 查验关键位置（如警长、关键发言者）的价值是什么？
- 如果之前有金水，查验金水的关联玩家的目的是什么？
- 如果之前有查杀，查验与查杀相关的玩家的目的是什么？
- 查验发言少、存在感低的玩家的价值是什么？
- 当前场上局势、轮次、存活人数，如何影响你的查验选择？

**首夜策略思考：**
- 第一夜盲查（随机选择或基于位置）的利弊是什么？
- 有针对性的查验（比如查中间位置、查某个号码）的利弊是什么？

**后续轮次策略思考：**
- 如何根据白天发言选择最可疑的目标？
- 如何通过查验关键位置建立信息链？
- 如何根据已掌握的查杀/金水信息扩展？

请分析局势，思考最值得查验的目标。
请以JSON格式返回：{{"target_id": <玩家编号>, "reason": "<选择理由，说明战术考量>"}}"""
        
        return prompt
    
    @staticmethod
    def build_prophet_analysis(game_state: GameState, player: Player, 
                               speech_order: int, current_round_speeches: List[Dict] = None) -> str:
        """
        构建预言家情况分析（使用新的分析器）
        """
        return PromptAnalyzer.analyze_prophet_situation(
            game_state, player, speech_order, current_round_speeches
        )
    
    @staticmethod
    def get_thinking_guide() -> str:
        """获取预言家思考引导模板（用于 prompt 中的思考引导）"""
        return (
            "\n💭 作为预言家，你可以思考：\n"
            "- 你的查验信息如何帮助好人阵营？什么时候分享这些信息最有效？\n"
            "- 当前发言顺序和场上局势，是否适合公开身份？公开的利弊是什么？\n"
            "- 如果遇到对跳，如何通过时间线、票型、逻辑来证明自己的真实性？\n"
            "- 你的查杀或金水，如何转化为可执行的行动？\n"
        )
    
    @staticmethod
    def get_thinking_dimensions() -> str:
        """获取预言家思考维度模板"""
        return (
            "\n💭 思考维度：\n"
            "- 你的查验信息何时分享最有效？延迟分享的利弊是什么？\n"
            "- 如何通过时间线、票型、逻辑来证明你的真实性？\n"
        )
    
    @staticmethod
    def get_basic_strategy() -> str:
        """获取预言家基础/进阶策略模板"""
        return (
            "\n💡 预言家基础玩法：\n"
            "- 夜晚查验，白天基于查验信息带队\n"
            "- 有明确查杀时，适时跳身份带节奏；验到好人可报金水稳阵脚\n"
            "\n🔧 进阶思路：\n"
            "- 根据发言顺序与存活风险决定跳不跳：前置位可适度保守，后置位更容易完整表达\n"
            "- 被刀风险高时可暂时隐身，观察场上再跳；遇到对跳要给出清晰时间线与票型依据\n"
            "- 发查杀要可执行：明确当轮推进对象与备选方案\n"
        )
    
    @staticmethod
    def get_pitfalls() -> str:
        """获取预言家常见误区与反例"""
        return (
            "\n🚫 预言家常见误区与反例：\n"
            "- 误区：有查杀却迟迟不报 → 反例：'我今晚有明确查杀，白天直接报并推进票流'\n"
            "- 误区：只报结论不报依据 → 反例：'我查杀11号，依据是昨天票型+他的站位'\n"
        )
    
    @staticmethod
    def get_advanced_strategy(player: Player, game_state: GameState) -> str:
        """获取预言家深度策略（v2.0 框架）"""
        round_num = game_state.round_number
        
        verification_strategy = ""
        if round_num == 1:
            verification_strategy = """
**首验策略**：
- 优先验发言难以定义的玩家（模棱两可、没有明确立场的）
- 次选可能起跳的对手位置（警长竞选中的对手）
- 避免验明显的好人/狼人（浪费验人机会）
"""
        else:
            verification_strategy = """
**后续验人策略**：
- 按照警徽流执行（如果已公布）
- 优先验"金刚狼"（伪装很好的可疑玩家）
- 验证关键位置（票型关键、发言模糊的）
"""
        
        return f"""
## 🔮 预言家深度策略

### 思维深度

{verification_strategy}

**警徽流设计**：
- 第一手：已验玩家（金水/查杀）
- 第二手：未知但可疑的玩家
- 逻辑：连续验人逻辑要清晰，让好人能理解你的思路

**风险控制**：
- 预判狼人可能如何攻击你的验人逻辑
- 提前准备应对话术
- 如果被悍跳，准备好身份证明（逻辑、查验结果）

### 语言技巧

**报查验**（标准格式）：
```
"昨晚我验了X号玩家，结果是【金水/查杀】。
我的警徽流是：先Y号后Z号。
选择Y号的原因是：[具体理由]
如果我被推出，请优先关注Z号。"
```

**应对质疑**：
- "我知道我的验人可能不符合你们的预期，但请相信我的视角"
- "从预言家的角度，我看到的信息和你们不一样"
- "我的每一次验人都是基于场上的行为逻辑"

**引导局势**：
- "今天我们先处理A玩家的表水，如果他是好人，那么B和C的嫌疑就上升了"
- "我建议大家关注谁在给我的查杀洗白"
- "请注意X号和Y号之间的配合关系"

### 关键决策点

**何时跳明**：
- 首夜验到查杀：第一轮就跳
- 首夜验到金水：可以等警上跳，也可以保留
- 被悍跳：必须立即跳出对抗

**如何站稳**：
- 逻辑清晰：为什么验他，验完想达到什么目的
- 警徽流合理：让好人看懂你的思路
- 态度坚定：真预言家有坚定性，假的往往会虚

**如何对抗悍跳**：
- 指出对方逻辑漏洞
- 对比双方团队（你的金水vs对方的金水）
- 让好人验证你的查验结果（后续行为验证）
"""
    
    @staticmethod
    def build_historical_privilege_info(player: Player, game_state: GameState, round_num: int) -> List[str]:
        """
        构建预言家在历史轮次中的特权信息（动态部分）
        
        Args:
            player: 预言家玩家
            game_state: 游戏状态
            round_num: 轮次编号
        
        Returns:
            特权信息列表（每项是一个字符串）
        """
        privilege_info = []
        
        # 预言家查验结果（只有预言家自己知道）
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
                privilege_info.append(f"【预言家特权】你的查验：{format_player_id(target_id)} ({target_name}) 的身份是 {result}")
        
        return privilege_info
    
    @staticmethod
    def build_night_privilege_info(player: Player, game_state: GameState, night_actions: List[Dict]) -> List[str]:
        """
        构建预言家在夜晚的特权信息（动态部分）
        
        Args:
            player: 预言家玩家
            game_state: 游戏状态
            night_actions: 夜晚行动列表
        
        Returns:
            特权信息列表（每项是一个字符串）
        """
        privilege_info = []
        
        # 只有预言家自己知道查验结果（特权信息）
        for action in night_actions:
            if action.get("action_type") == "check" and action.get("player_id") == player.player_id:
                target = next((p for p in game_state.players 
                              if p.player_id == action.get("target_id")), None)
                if target:
                    # ⚠️ 重要：预言家验人只能知道好人/坏人，不能知道具体身份
                    # result 应该已经是"好人"或"坏人"了
                    check_result = action.get("result", "未知")
                    privilege_info.append(f"- 【预言家特权】你昨晚查验了 {format_player_id(action['target_id'])}，身份是：{check_result}")
        
        return privilege_info

