"""
角色相关的 Prompt 模块

包含所有角色的 prompt 定义和角色知识管理。
"""

from .role_knowledge import RolePromptKnowledge
from .common_prompts import (
    CommonPrompts,
    format_player_id,
    build_role_strategy_text,
    build_role_pitfalls_text,
    get_role_strategy,
)

__all__ = [
    'RolePromptKnowledge',
    'CommonPrompts',
    'format_player_id',
    'build_role_strategy_text',
    'build_role_pitfalls_text',
    'get_role_strategy',
]

