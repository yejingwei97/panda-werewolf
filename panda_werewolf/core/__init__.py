"""
核心模块
"""
from .game_state import GameState, GameEvent
from .info_permission import (
    InfoVisibility, GameInfo, InfoPermission, 
    INFO_TYPE_TEMPLATES, create_info
)
from .game_info_manager import GameInfoManager
from .god_role import GodRole
from .player_memory import PlayerMemory

# 延迟导入GameEngine避免循环依赖
def __getattr__(name):
    if name == 'GameEngine':
        from .game_engine import GameEngine
        return GameEngine
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    'GameState',
    'GameEvent',
    'GameEngine',
    'InfoVisibility',
    'GameInfo',
    'InfoPermission',
    'INFO_TYPE_TEMPLATES',
    'create_info',
    'GameInfoManager',
    'GodRole',
    'PlayerMemory',
]
