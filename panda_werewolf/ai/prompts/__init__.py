"""
Prompt 管理模块
将所有 prompt 相关的代码模块化管理

目录结构（两级目录）：
- roles/                    # 角色相关的 prompts
  - role_knowledge.py       # 角色特定知识和策略模板（统一入口）
  - common_prompts.py       # 通用prompt（发言、投票、遗言）
  - prophet_prompts.py      # 预言家相关prompt
  - werewolf_prompts.py     # 狼人相关prompt
  - witch_prompts.py        # 女巫相关prompt
  - hunter_prompts.py       # 猎人相关prompt
  - wolf_king_prompts.py    # 狼王相关prompt
  - sheriff_prompts.py      # 警长相关prompt
- core/                     # 核心功能模块
  - prompt_builder.py       # 统一的入口类（已整合 v2.0 深度思维框架）
  - base_rules.py           # 基础游戏规则和逻辑框架
  - core_thinking.py        # v2.0核心思维框架
  - language_mastery.py     # v2.0语言技巧和心理战术
  - utils.py                # 通用工具函数

使用方式：
    from panda_werewolf.ai.prompts import PromptBuilder
    # PromptBuilder 自动使用 v2.0 深度思维框架
    prompt = PromptBuilder.build_speech_prompt(player, game_state, speech_order)
"""

from .core.base_rules import BasePromptRules, PromptAnalyzer
from .roles.role_knowledge import RolePromptKnowledge
from .core.prompt_builder import (
    PromptBuilder,
    format_player_id,
    build_role_strategy_text,
    build_role_pitfalls_text,
)

# v2.0 深度思维框架模块
from .core.core_thinking import CoreThinkingFramework, SituationAwareness
from .core.language_mastery import LanguageMastery, PsychologicalWarfare
from .roles.common_prompts import get_role_strategy
__all__ = [
    # 核心类
    'PromptBuilder',  # 统一入口，已整合 v2.0 深度思维框架
    
    # 基础规则
    'BasePromptRules',
    'PromptAnalyzer',
    
    # 角色知识
    'RolePromptKnowledge',
    
    # 工具函数
    'format_player_id',
    'build_role_strategy_text',
    'build_role_pitfalls_text',
    
    # v2.0 深度思维框架（已自动整合到 PromptBuilder）
    'CoreThinkingFramework',
    'SituationAwareness',
    'LanguageMastery',
    'PsychologicalWarfare',
    'get_role_strategy',  # 统一入口，从 common_prompts 导入
]

