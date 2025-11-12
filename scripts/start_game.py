#!/usr/bin/env python3
"""
AI狼人杀游戏启动器
自动检查和设置环境
"""
import sys
import os

def check_and_install_dependencies():
    """检查依赖"""
    missing = []
    
    try:
        import openai
    except ImportError:
        missing.append("openai")
    
    try:
        import aiohttp
    except ImportError:
        missing.append("aiohttp")
    
    try:
        import yaml
    except ImportError:
        missing.append("pyyaml")
    
    if missing:
        print("=" * 60)
        print("❌ 缺少依赖包，请在虚拟环境中安装：")
        print("=" * 60)
        print(f"pip install {' '.join(missing)}")
        print("=" * 60)
        return False
    
    return True

def setup_pythonpath():
    """设置PYTHONPATH"""
    # 获取panda_factor路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    panda_factor = os.path.join(parent_dir, "panda_factor")
    
    panda_common = os.path.join(panda_factor, "panda_common")
    panda_llm = os.path.join(panda_factor, "panda_llm")
    
    paths = []
    if os.path.exists(panda_common):
        paths.append(panda_common)
    if os.path.exists(panda_llm):
        paths.append(panda_llm)
    
    if paths:
        current_path = os.environ.get('PYTHONPATH', '')
        new_path = ':'.join(paths)
        if current_path:
            os.environ['PYTHONPATH'] = f"{new_path}:{current_path}"
        else:
            os.environ['PYTHONPATH'] = new_path
        return True
    else:
        print("⚠️  警告: 未找到panda_common或panda_llm模块")
        print(f"   查找路径: {panda_factor}")
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("AI狼人杀游戏 - 启动检查")
    print("=" * 60)
    
    # 检查虚拟环境
    if not os.environ.get('VIRTUAL_ENV'):
        print("⚠️  警告: 未检测到虚拟环境")
        print("   建议使用 run.sh 启动脚本，它会自动创建和激活虚拟环境")
        print()
    
    # 检查依赖
    if not check_and_install_dependencies():
        sys.exit(1)
    
    # 设置PYTHONPATH
    setup_pythonpath()
    
    # 切换到项目目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # 运行游戏
    try:
        # 设置PYTHONPATH以确保可以导入panda_common
        script_dir = os.path.dirname(os.path.abspath(__file__))
        panda_factor = os.path.join(os.path.dirname(script_dir), "panda_factor")
        panda_common_path = os.path.join(panda_factor, "panda_common")
        panda_llm_path = os.path.join(panda_factor, "panda_llm")
        
        if os.path.exists(panda_common_path) and panda_common_path not in sys.path:
            sys.path.insert(0, panda_common_path)
        if os.path.exists(panda_llm_path) and panda_llm_path not in sys.path:
            sys.path.insert(0, panda_llm_path)
        
        from panda_werewolf.core.game_engine import GameEngine
        import asyncio
        
        # 如果panda_common不可用，使用简单的logger
        try:
            from panda_common.logger_config import logger
        except ImportError:
            import logging
            logger = logging.getLogger(__name__)
            logger.setLevel(logging.INFO)
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
            logger.addHandler(handler)
        
        async def run():
            from panda_werewolf.config import get_config
            config = get_config()
            print("\n" + "=" * 60)
            print("AI狼人杀游戏 - 使用千问模型")
            print("=" * 60)
            print()
            engine = GameEngine(num_players=config.game.default_num_players, board_name=config.game.default_board)
            result = await engine.run_game()
            print("\n" + "=" * 60)
            print("游戏结束！")
            print("=" * 60)
            print(f"结果：{result['result']}")
            print(f"总轮次：{result['rounds']}")
        
        asyncio.run(run())
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
