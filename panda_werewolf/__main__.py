"""
AI狼人杀游戏主入口
"""
import asyncio
import sys
from panda_werewolf.core.game_engine import GameEngine
from panda_werewolf.config import get_config
from panda_common.logger_config import logger


async def main():
    """主函数"""
    try:
        # 初始化配置（会自动加载 .env 文件）
        config = get_config()
        
        print("=" * 60)
        print("AI狼人杀游戏")
        print("=" * 60)
        print()
        
        # 从统一配置读取默认玩家数
        num_players = config.game.default_num_players
        
        # 创建游戏引擎
        engine = GameEngine(num_players=num_players, board_name=config.game.default_board)
        
        # 运行游戏
        result = await engine.run_game()
        
        print("\n游戏结束！")
        print(f"结果：{result['result']}")
        print(f"总轮次：{result['rounds']}")
        
    except KeyboardInterrupt:
        logger.info("游戏被用户中断")
        sys.exit(0)
    except Exception as e:
        logger.error(f"游戏运行出错: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

