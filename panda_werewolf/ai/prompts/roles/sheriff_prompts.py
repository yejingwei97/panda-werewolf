"""
警长 Prompt 构建器
"""
from typing import List, Dict, Any, Optional
from panda_werewolf.models.player import Player
from panda_werewolf.core.game_state import GameState
from .common_prompts import format_player_id, build_role_strategy_text


class SheriffPrompts:
    """警长 Prompt 构建器"""
    
    @staticmethod
    def _get_seer_strategy() -> str:
        """获取预言家的上警策略（引导性，不提供具体信息）"""
        return """- 预言家：通常倾向上警，通过公开表达立场与思路来带队；是否明示查验由你自行斟酌。"""
    
    @staticmethod
    def _get_witch_strategy() -> str:
        """获取女巫的上警策略（引导性，不提供具体信息）"""
        return """- 女巫：上警与否以风险控制为先；避免不必要暴露，除非对局势稳定有明显帮助。"""
    
    @staticmethod
    def _get_hunter_strategy() -> str:
        """获取猎人的上警策略（引导性，不提供具体信息）"""
        return """- 猎人：可上警建立可信度并带队；注意生存与资源价值的平衡。"""
    
    @staticmethod
    def _get_villager_strategy() -> str:
        """获取村民的上警策略（引导性，不提供具体信息）"""
        return """- 村民：一般更偏向警下，通过投票影响结果；如有清晰判断或带队能力，再考虑上警。"""
    
    @staticmethod
    def _get_werewolf_strategy() -> str:
        """获取狼人的上警策略（引导性，不提供具体信息）"""
        return """- 狼人：是否上警取决于队伍配合与风险；避免同质化行动，兼顾声东击西与下场投票价值。"""
    
    @staticmethod
    def _get_role_specific_strategy(player: Player) -> str:
        """根据玩家身份获取对应的上警策略"""
        role_name = player.role.name
        if role_name == "预言家":
            return SheriffPrompts._get_seer_strategy()
        elif role_name == "女巫":
            return SheriffPrompts._get_witch_strategy()
        elif role_name == "猎人":
            return SheriffPrompts._get_hunter_strategy()
        elif role_name == "村民":
            return SheriffPrompts._get_villager_strategy()
        elif role_name == "狼人":
            return SheriffPrompts._get_werewolf_strategy()
        else:
            # 默认策略（适用于其他角色）
            return f"""**{role_name}**：
- 思考：作为{role_name}，上警是否符合你的战略目标？
- 思考：你是否有特权信息需要传播？
- 思考：上警的收益和代价分别是什么？"""
    
    @staticmethod
    def build_candidacy_prompt(player: Player, game_state: GameState, player_memory=None) -> str:
        """
        构建“是否上警”引导提示（仅引导，不内嵌任何额外信息）
        
        Args:
            player: 当前玩家
            game_state: 游戏状态
            player_memory: 玩家记忆对象（可选，用于获取特权信息）
        
        Returns:
            完整的提示词
        """
        prompt = f"""现在是上警决策阶段（是否竞选警长）。

=== 要点（简版）===
- 信息：仅用事件总线已出现内容，不臆造
- 权衡：上警失去警下投票；不上警保留投票
- 身份导向：{player.role.name}（{"好人阵营" if player.role.team.value == "good" else "狼人阵营"}）
{SheriffPrompts._get_role_specific_strategy(player)}

请仅输出决策与极简理由（≤2句）：
- 格式：是 或 否；后接1-2句权衡理由"""
        return prompt
    
    @staticmethod
    def build_campaign_speech_prompt(player: Player, game_state: GameState,
                                    candidates: List[int], player_memory=None) -> str:
        """
        构建“警上发言策略”引导提示（仅引导，不内嵌任何额外信息）
        
        Args:
            player: 竞选玩家
            game_state: 游戏状态
            candidates: 候选人列表
            player_memory: 玩家记忆对象（可选，用于获取特权信息）
        
        Returns:
            完整的提示词
        """
        prompt = f"""现在是警上发言环节（竞选发言）。

=== 要点（简版）===
- 仅用事件总线已出现内容，勿臆造、勿泄露夜晚细节
- 开场：表明身份与是否竞选，给出核心主张
- 计划：当日推进/验证路径，简洁可执行
- 约束：不过度暴露，注意风险-收益
- 长度：≤100字，直给要点

请直接输出发言内容（不复述上下文）。"""
        return prompt
    
    @staticmethod
    def build_withdraw_prompt(player: Player, game_state: GameState,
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
        prompt = f"""警上发言结束，请决定是否退水（退出竞选）。

=== 要点（简版）===
- 角色：{player.role.name}（{"好人阵营" if player.role.team.value == "good" else "狼人阵营"}）
- 候选：{', '.join([format_player_id(c) for c in candidates])}
- 权衡：带队价值 vs 暴露风险 vs 警下投票权

请直接回答：是 或 否。"""
        return prompt
    
    @staticmethod
    def build_vote_prompt(player: Player, game_state: GameState, candidates: List[int]) -> str:
        """
        构建“警下投票策略”引导提示（仅引导，不内嵌任何额外信息）
        
        Args:
            player: 当前玩家
            game_state: 游戏状态
            candidates: 候选人列表
        
        Returns:
            完整的提示词
        """
        # 警下投票：若当前玩家在候选人中则无投票权
        is_candidate = player.player_id in candidates
        if is_candidate:
            return """现在是选警投票阶段。

你是警上玩家（候选人），没有投票权。
请仅输出：{"target_id": null, "reason": "上警无投票权"}"""

        prompt = f"""现在是选警投票阶段（警下投票）。

=== 要点（简版）===
- 信息：仅基于事件总线已出现内容判断
- 目标：最大化阵营胜率与信息价值
- 身份：神职授徽利弊、对跳真伪与可验证性
- 风险：授徽错误代价、后续校验路径（再验/警徽流）

请以JSON返回：{{"target_id": <候选人编号>, "reason": "<1-3句关键依据>"}}
"""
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
        
        prompt = f"""你是警长，需要决定本轮白天发言顺序；你最后发言用于归票。

{build_role_strategy_text(player, game_state)}

=== 当前状态 ===
你是：{format_player_id(player.player_id)} (警长)
存活玩家（除你外）：{alive_others_info}{deaths_info}

=== 要点（简版）===
- 你最后发言
- 起点：警左 {left_info} 或 警右 {right_info}
- 方向：顺时针（编号小→大）或逆时针（大→小）
- 战术：让关键位先/后说以影响信息与节奏

请以JSON返回：
{{"start_from": "left" 或 "right", "direction": "clockwise" 或 "counterclockwise", "reason": "<一句理由>"}}"""
        
        return prompt

