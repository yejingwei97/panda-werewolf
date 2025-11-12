"""
猎人 Prompt 构建器
"""
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState
from .common_prompts import format_player_id, build_role_strategy_text


class HunterPrompts:
    """猎人 Prompt 构建器"""
    
    @staticmethod
    def build_shot_prompt(player: Player, game_state: GameState) -> str:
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
{"⚠️  你被女巫毒死，无法开枪" if player.was_poisoned else ""}
{"⚠️  你自爆，无法开枪" if player.is_suicide else ""}
{"✅ 你可以开枪带走一名玩家（建议带走狼人或关键坏人）" if not player.was_poisoned and not player.is_suicide else ""}

=== 当前存活玩家 ===
{", ".join([f"{format_player_id(p.player_id)} ({p.name})" for p in game_state.alive_players])}

💡 开枪要点（简版）：
- 优先带走明确或高度可疑的狼人/关键煽动位
- 不确定时，宁可保守也尽量不误伤好人
- 被公投时可考虑带走领票或强推进的可疑位

请以JSON返回：{{"target_id": <玩家编号或null>, "reason": "<一句理由；若不开枪，写明原因>"}}"""
        return prompt
    
    @staticmethod
    def get_thinking_guide() -> str:
        """获取猎人思考引导模板（用于 prompt 中的思考引导）"""
        return (
            "\n💭 作为猎人，你可以思考：\n"
            "- 如何在不暴露身份的前提下，为好人阵营贡献价值？\n"
            "- 如果被投票出局，开枪带走谁最有利于好人阵营？\n"
            "- 如何通过发言和投票，自然地展现好人视角？\n"
        )
    
    @staticmethod
    def get_thinking_dimensions() -> str:
        """获取猎人思考维度模板"""
        return (
            "\n💭 思考维度：\n"
            "- 如何通过发言展现好人视角，而不是依赖\"带枪\"身份？\n"
            "- 如果被投票出局，开枪带走谁最有利于好人阵营？\n"
        )
    
    @staticmethod
    def get_basic_strategy() -> str:
        """获取猎人基础/进阶策略模板"""
        return (
            "\n💡 猎人基础玩法：\n"
            "- 死亡可开枪（被女巫毒死不可开枪）\n"
            "- 平时稳住身份，避免被误投\n"
            "\n🔧 进阶思路：\n"
            "- 站位与视角要自然，避免暴露'带枪语气'\n"
            "- 临死前的信息价值最大：若被公投上升，提前给出枪口备选与理由\n"
            "- 枪口以团队胜率为先，不做情绪枪\n"
        )
    
    @staticmethod
    def get_pitfalls() -> str:
        """获取猎人常见误区与反例"""
        return (
            "\n🚫 猎人常见误区与反例：\n"
            "- 误区：情绪枪 → 反例：'带走逻辑最像狼的人，理由是…'\n"
            "- 误区：白天以枪压人暴露过度 → 反例：'稳态发言，不靠枪权建立身份'\n"
        )
    
    @staticmethod
    def get_advanced_strategy(player: Player, game_state: GameState) -> str:
        """获取猎人深度策略（v2.0 框架）"""
        return """
## 🎯 猎人深度策略

### 思维深度

**威慑计算**：
- **场上威慑**：只要你活着，狼人刀你就是亏的（1换1但你能选择带谁）
- **心理博弈**：狼人可能赌你不是猎人，或者用女巫毒你（毒死不能开枪）
- **身份暴露**：跳明后威慑更强，但也可能被毒

**开枪目标选择**：
- **被推出时**：带走最可疑的狼人（基于逻辑分析）
- **被刀时**：带走已知的狼人或关键煽动位
- **不确定时**：宁可不开枪，也不要误伤好人（但这个选择要慎重）

**身份管理**：
- **隐藏阶段**：前期不暴露，作为威慑存在
- **暗示阶段**：说"我有特殊身份"，让狼人猜测
- **明跳阶段**：直接跳明，表明"刀我就带人"

### 语言技巧

**隐含威慑**：
```
"我这个人比较直，谁想推我可以试试看"
"我建议大家不要轻易推有身份的人"
```

**明确警告**：
```
"我是猎人，狼队可以考虑清楚要不要刀我"
"我手里有枪，谁出我谁就要承担后果"
```

**开枪宣言**：
```
"我开枪带X号，原因是：
1. 他第三轮发言的逻辑矛盾
2. 他一直在给明确的狼洗白
3. 他的投票记录和发言不一致"
```

**不开枪说明**（如果选择不开枪）：
```
"我开枪目标不明确，不想误伤好人"
"场上局势还不够清晰，我保留这一枪"
（注意：这个选择要非常慎重，通常应该开枪）
```

### 关键决策点

**何时跳明身份**：
- 被强推时：跳明避免被推
- 验证信息时：用身份增强发言可信度
- 带节奏时：明确身份后好人更愿意跟
- 后期关键时刻：用身份压票型

**开枪还是不开枪**：
- 95%的情况：应该开枪，这是你的价值
- 5%的情况：实在不确定目标，可以不开（但要承担"浪费猎人"的压力）

**开枪目标优先级**：
1. 确定的狼人（有实锤证据）
2. 高度可疑的玩家（逻辑分析）
3. 关键煽动位（虽不确定但危害大）
4. 绝不带好人（除非你有90%+把握）

**如何避免被毒**：
- 不要太早跳明（给女巫毒你的机会）
- 跳明后强调"我被毒死不能开枪"
- 如果被女巫误毒，尽力辩解身份
"""

