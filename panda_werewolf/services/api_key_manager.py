"""
API Key 统一配置管理器
支持多种配置方式，确保一致性
"""
import os
from typing import List, Optional
from panda_common.logger_config import logger


class APIKeyLoader:
    """
    API Key 统一加载器
    
    支持3种配置方式（优先级从高到低）：
    1. {PREFIX}_API_KEYS: 逗号分隔的多个keys，如 "key1,key2,key3"
    2. {PREFIX}_API_KEY_0, {PREFIX}_API_KEY_1, ... : 多个环境变量
    3. {PREFIX}_API_KEY: 单个key
    
    示例：
        # 千问
        QIANWEN_API_KEYS=key1,key2,key3
        或
        QIANWEN_API_KEY_0=key1
        QIANWEN_API_KEY_1=key2
        或
        QIANWEN_API_KEY=key1
        
        # DeepSeek
        DEEPSEEK_API_KEYS=key1,key2,key3
        或
        DEEPSEEK_API_KEY=key1
    """
    
    @staticmethod
    def load_api_keys(prefix: str, required: bool = True) -> List[str]:
        """
        从环境变量加载 API Keys
        
        Args:
            prefix: 环境变量前缀，如 "QIANWEN", "DEEPSEEK"
            required: 是否必须配置（如果为True且未找到则抛出异常）
        
        Returns:
            API keys 列表
        
        Raises:
            ValueError: 如果 required=True 且未找到任何 API key
        """
        api_keys = []
        
        # 方式1: 从单个环境变量读取（逗号分隔）
        # 例如: QIANWEN_API_KEYS=key1,key2,key3
        keys_str = os.getenv(f"{prefix}_API_KEYS", "")
        if keys_str:
            api_keys = [key.strip() for key in keys_str.split(",") if key.strip()]
            logger.info(f"从 {prefix}_API_KEYS 加载了 {len(api_keys)} 个 API key")
        
        # 方式2: 从多个环境变量读取
        # 例如: QIANWEN_API_KEY_0, QIANWEN_API_KEY_1, ...
        if not api_keys:
            index = 0
            while True:
                key = os.getenv(f"{prefix}_API_KEY_{index}", None)
                if key:
                    api_keys.append(key.strip())
                    index += 1
                else:
                    break
            if api_keys:
                logger.info(f"从 {prefix}_API_KEY_{{0..{len(api_keys)-1}}} 加载了 {len(api_keys)} 个 API key")
        
        # 方式3: 从单个环境变量读取（支持逗号分隔的多个key）
        # 例如: QIANWEN_API_KEY=key1 或 QIANWEN_API_KEY=key1,key2,key3
        if not api_keys:
            single_key = os.getenv(f"{prefix}_API_KEY", None)
            if single_key:
                # 检查是否包含逗号（多个key）
                if "," in single_key:
                    api_keys = [key.strip() for key in single_key.split(",") if key.strip()]
                    logger.info(f"从 {prefix}_API_KEY 加载了 {len(api_keys)} 个 API key（逗号分隔）")
                else:
                    api_keys = [single_key.strip()]
                    logger.info(f"从 {prefix}_API_KEY 加载了 1 个 API key")
        
        # 检查是否必须配置
        if not api_keys and required:
            raise ValueError(
                f"未找到 {prefix} 的 API Keys！请设置环境变量：\n"
                f"  方式1: {prefix}_API_KEYS=key1,key2,key3  (推荐，支持多个key)\n"
                f"  方式2: {prefix}_API_KEY_0=key1, {prefix}_API_KEY_1=key2, ...\n"
                f"  方式3: {prefix}_API_KEY=key1 或 {prefix}_API_KEY=key1,key2,key3  (单个或多个key，支持逗号分隔)\n"
                f"详见 API_KEY_SETUP.md"
            )
        
        return api_keys
    
    @staticmethod
    def get_key_for_player(api_keys: List[str], player_id: int) -> str:
        """
        为玩家分配 API key（轮询分配）
        
        Args:
            api_keys: API keys 列表
            player_id: 玩家ID (从1开始)
        
        Returns:
            分配的 API key
        """
        if not api_keys:
            raise ValueError("API keys 列表为空")
        
        # 轮询分配：Player 1-3用key[0], Player 4-6用key[1], ...
        key_index = (player_id - 1) % len(api_keys)
        return api_keys[key_index]
    
    @staticmethod
    def get_key_by_index(api_keys: List[str], index: int) -> str:
        """
        根据索引获取 API key
        
        Args:
            api_keys: API keys 列表
            index: 索引（从0开始）
        
        Returns:
            API key
        """
        if not api_keys:
            raise ValueError("API keys 列表为空")
        
        return api_keys[index % len(api_keys)]


class ServiceAPIKeys:
    """预定义的服务API Key前缀"""
    QIANWEN = "QIANWEN"
    DEEPSEEK = "DEEPSEEK"
    DEEPSEEK_REASONER = "DEEPSEEK_REASONER"  # 可选，默认使用 DEEPSEEK
    OPENAI = "OPENAI"
    CLAUDE = "CLAUDE"

