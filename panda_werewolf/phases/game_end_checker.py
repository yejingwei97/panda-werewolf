"""
游戏结束判定
"""
from panda_werewolf.core.game_state import GameState


class GameEndChecker:
    """游戏结束检查器"""
    
    @staticmethod
    def check(game_state: GameState) -> tuple[bool, str]:
        """
        检查游戏是否结束
        
        Args:
            game_state: 游戏状态
        
        Returns:
            (是否结束, 游戏结果描述)
        """
        result = game_state.check_game_end()
        if result:
            game_state.phase = "ended"
            game_state.game_result = result
            return True, result
        
        return False, ""

