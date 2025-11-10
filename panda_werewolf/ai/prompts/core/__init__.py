"""
核心 Prompt 功能模块

包含基础规则、思维框架、语言技巧和统一的 prompt 构建器。
"""

from .base_rules import BasePromptRules, PromptAnalyzer
from .prompt_builder import PromptBuilder
from .core_thinking import CoreThinkingFramework, SituationAwareness
from .language_mastery import LanguageMastery, PsychologicalWarfare

__all__ = [
    'BasePromptRules',
    'PromptAnalyzer',
    'PromptBuilder',
    'CoreThinkingFramework',
    'SituationAwareness',
    'LanguageMastery',
    'PsychologicalWarfare',
]

