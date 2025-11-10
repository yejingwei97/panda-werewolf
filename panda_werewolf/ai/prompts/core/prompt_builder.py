"""
统一的 Prompt 构建器入口
整合各个模块的 prompt 构建功能
使用 v2.0 深度思维框架（已整合，无需配置）
"""
from typing import List, Dict, Optional
from ..roles.common_prompts import (
    CommonPrompts,
    format_player_id,
    build_role_strategy_text,
    build_role_pitfalls_text
)
from ..roles.prophet_prompts import ProphetPrompts
from ..roles.werewolf_prompts import WerewolfPrompts
from ..roles.witch_prompts import WitchPrompts
from ..roles.hunter_prompts import HunterPrompts
from ..roles.wolf_king_prompts import WolfKingPrompts
from ..roles.sheriff_prompts import SheriffPrompts
from .base_rules import BasePromptRules, PromptAnalyzer
from ..roles.role_knowledge import RolePromptKnowledge

# v2.0 深度思维框架（延迟导入避免循环依赖）
_core_thinking = None
_situation_awareness = None
_language_mastery = None
_psychological_warfare = None
_role_strategies_advanced = None


def _get_v2_modules():
    """延迟导入 v2.0 框架模块（避免循环依赖）"""
    global _core_thinking, _situation_awareness, _language_mastery, _psychological_warfare, _role_strategies_advanced
    
    if _core_thinking is None:
        from .core_thinking import CoreThinkingFramework, SituationAwareness
        from .language_mastery import LanguageMastery, PsychologicalWarfare
        from ..roles.common_prompts import get_role_strategy
        _core_thinking = CoreThinkingFramework
        _situation_awareness = SituationAwareness
        _language_mastery = LanguageMastery
        _psychological_warfare = PsychologicalWarfare
        _role_strategies_advanced = get_role_strategy
    
    return _core_thinking, _situation_awareness, _language_mastery, _psychological_warfare, _role_strategies_advanced


class PromptBuilder:
    """
    统一的 Prompt 构建器
    
    这个类整合了所有 prompt 构建功能，按角色模块化组织。
    """
    
    # ==================== 发言相关 ====================
    
    @staticmethod
    def build_speech_prompt(player, game_state, speech_order: int, current_round_speeches: List[Dict] = None):
        """
        构建白天发言 prompt（使用 v2.0 深度思维框架）
        """
        # 获取基础 prompt
        base_prompt = CommonPrompts.build_speech_prompt(
            player, game_state, speech_order, current_round_speeches
        )
        
        # 使用 v2.0 深度思维框架
        CoreThinkingFramework, SituationAwareness, LanguageMastery, PsychologicalWarfare, get_role_strategy = _get_v2_modules()
        
        is_werewolf = player.role.team.value == "evil"
        
        # 构建增强框架
        thinking_framework = CoreThinkingFramework.build_complete_framework(player, game_state)
        situation = SituationAwareness.get_complete_awareness(game_state)
        language_guide = LanguageMastery.get_complete_language_guide(is_werewolf)
        role_strategy = get_role_strategy(player, game_state)
        psychology = PsychologicalWarfare.get_complete_psychology_tactics(is_werewolf)
        
        # 整合成完整 prompt
        enhanced_prompt = f"""
# 🎮 狼人杀游戏 - 第{game_state.round_number}轮发言

你是 **{player.player_id}号玩家**，真实身份是 **{player.role.name}**。

---

{thinking_framework}

---

{situation}

---

{language_guide}

---

{role_strategy}

---

{psychology}

---

# 📋 当前局内信息

{base_prompt}

---

# 🎯 当前任务

你现在是第 **{speech_order}** 个发言的玩家。

### 发言要求：
1. **运用核心思维框架**：快速过一遍思维循环，确保决策符合整体战略
2. **使用专业术语**：自然融入黑话术语，让发言更专业
3. **控制信息量**：根据你的阵营和策略控制信息释放
4. **保持身份一致**：确保发言符合你声称的身份
5. **自然流畅**：不要明确提及框架内容，让发言听起来自然

### 发言长度：
- **严格要求：控制在100字以内**
- 包含：立场表态、逻辑分析、投票倾向
- 风格：专业但不刻意，有理有据，简洁有力

### 输出格式：
直接输出你的发言内容，不需要JSON格式。发言应该是第一人称口吻，就像真人玩家在说话。

---

**现在请生成你的发言：**
"""
        return enhanced_prompt
    
    @staticmethod  
    def build_last_words_prompt(*args, **kwargs):
        """构建遗言 prompt"""
        return CommonPrompts.build_last_words_prompt(*args, **kwargs)
    
    # ==================== 夜晚行动相关 ====================
    
    @staticmethod
    def build_night_action_prompt(player, game_state, action_type, **kwargs):
        """
        构建夜晚行动 prompt（狼人讨论/预言家查验等，使用 v2.0 深度思维框架）
        
        Args:
            player: 玩家对象
            game_state: 游戏状态
            action_type: 行动类型（attack/check/werewolf_discussion）
            **kwargs: 其他参数
        """
        # 获取基础 prompt
        if action_type == "check":
            base_prompt = ProphetPrompts.build_check_prompt(player, game_state)
        elif action_type == "werewolf_discussion":
            base_prompt = WerewolfPrompts.build_discussion_prompt(
                player, game_state,
                previous_discussions=kwargs.get("previous_discussions"),
                discussion_order=kwargs.get("discussion_order", 1),
                total_werewolves=kwargs.get("total_werewolves", 1)
            )
        elif action_type == "attack":
            base_prompt = WerewolfPrompts.build_attack_prompt(player, game_state)
        else:
            base_prompt = f"请执行{action_type}行动。"
        
        # 使用 v2.0 深度思维框架
        CoreThinkingFramework, SituationAwareness, LanguageMastery, PsychologicalWarfare, get_role_strategy = _get_v2_modules()
        
        # 构建增强框架
        thinking = CoreThinkingFramework.get_identity_cognition(player, game_state)
        situation = SituationAwareness.get_complete_awareness(game_state)
        role_strategy = get_role_strategy(player, game_state)
        
        enhanced_prompt = f"""
# 🌙 夜晚阶段行动决策

{thinking}

{situation}

{role_strategy}

---

{base_prompt}

---

**请基于以上框架做出决策，输出JSON格式的行动。**
"""
        return enhanced_prompt
    
    @staticmethod
    def build_werewolf_final_vote_prompt(*args, **kwargs):
        """构建狼人最终投票 prompt"""
        return WerewolfPrompts.build_final_vote_prompt(*args, **kwargs)
    
    @staticmethod
    def build_witch_action_prompt(*args, **kwargs):
        """构建女巫行动 prompt"""
        return WitchPrompts.build_action_prompt(*args, **kwargs)
    
    @staticmethod
    def build_hunter_shot_prompt(*args, **kwargs):
        """构建猎人开枪 prompt"""
        return HunterPrompts.build_shot_prompt(*args, **kwargs)
    
    @staticmethod
    def build_wolf_king_shot_prompt(*args, **kwargs):
        """构建狼王开枪 prompt"""
        return WolfKingPrompts.build_shot_prompt(*args, **kwargs)
    
    # ==================== 投票相关 ====================
    
    @staticmethod
    def build_vote_prompt(player, game_state):
        """
        构建白天投票 prompt（使用 v2.0 深度思维框架）
        """
        # 获取基础 prompt
        base_prompt = CommonPrompts.build_vote_prompt(player, game_state)
        
        # 使用 v2.0 深度思维框架
        CoreThinkingFramework, SituationAwareness, LanguageMastery, PsychologicalWarfare, get_role_strategy = _get_v2_modules()
        
        is_werewolf = player.role.team.value == "evil"
        
        # 构建增强框架
        thinking = CoreThinkingFramework.get_identity_cognition(player, game_state)
        situation = SituationAwareness.get_complete_awareness(game_state)
        psychology = PsychologicalWarfare.get_complete_psychology_tactics(is_werewolf)
        
        enhanced_prompt = f"""
# 🗳️ 投票阶段决策

{thinking}

{situation}

{psychology}

---

{base_prompt}

---

**请基于以上框架做出投票决策，输出JSON格式。**
"""
        return enhanced_prompt
    
    # ==================== 警长相关 ====================
    
    @staticmethod
    def build_sheriff_candidacy_prompt(*args, **kwargs):
        """构建警长竞选决策 prompt"""
        return SheriffPrompts.build_candidacy_prompt(*args, **kwargs)
    
    @staticmethod
    def build_sheriff_campaign_speech_prompt(*args, **kwargs):
        """构建警上竞选发言 prompt"""
        return SheriffPrompts.build_campaign_speech_prompt(*args, **kwargs)
    
    @staticmethod
    def build_sheriff_withdraw_prompt(*args, **kwargs):
        """构建退水决策 prompt"""
        return SheriffPrompts.build_withdraw_prompt(*args, **kwargs)
    
    @staticmethod
    def build_sheriff_vote_prompt(*args, **kwargs):
        """构建投票选警长 prompt"""
        return SheriffPrompts.build_vote_prompt(*args, **kwargs)
    
    @staticmethod
    def build_speech_order_decision_prompt(*args, **kwargs):
        """构建警长决定发言顺序 prompt"""
        return SheriffPrompts.build_speech_order_decision_prompt(*args, **kwargs)
    
    # ==================== 内部方法 ====================
    
    @staticmethod
    def _build_prophet_analysis(*args, **kwargs):
        """构建预言家情况分析（内部使用）"""
        return ProphetPrompts.build_prophet_analysis(*args, **kwargs)


# 导出常用工具函数
__all__ = [
    'PromptBuilder',
    'format_player_id',
    'build_role_strategy_text', 
    'build_role_pitfalls_text',
    'BasePromptRules',
    'PromptAnalyzer',
    'RolePromptKnowledge',
]
