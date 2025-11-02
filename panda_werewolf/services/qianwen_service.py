"""
阿里云千问模型服务
"""
import os
from openai import OpenAI
from typing import List, Dict, Any
import traceback
from panda_common.logger_config import logger


class QianwenService:
    """阿里云千问模型服务"""
    
    # API Keys池（延迟加载，从环境变量读取）
    _API_KEYS = None
    
    @classmethod
    def _load_api_keys(cls) -> list:
        """
        从环境变量加载 API Keys
        
        环境变量格式：
        - QIANWEN_API_KEYS: 逗号分隔的多个 API keys，例如 "key1,key2,key3"
        或者
        - QIANWEN_API_KEY_0, QIANWEN_API_KEY_1, ... 等多个环境变量
        
        Returns:
            API keys 列表
        """
        api_keys = []
        
        # 方式1: 从单个环境变量读取（逗号分隔）
        keys_str = os.getenv("QIANWEN_API_KEYS", "")
        if keys_str:
            api_keys = [key.strip() for key in keys_str.split(",") if key.strip()]
        
        # 方式2: 从多个环境变量读取（QIANWEN_API_KEY_0, QIANWEN_API_KEY_1, ...）
        if not api_keys:
            index = 0
            while True:
                key = os.getenv(f"QIANWEN_API_KEY_{index}", None)
                if key:
                    api_keys.append(key)
                    index += 1
                else:
                    break
        
        # 如果都没有，尝试读取单个 QIANWEN_API_KEY
        if not api_keys:
            single_key = os.getenv("QIANWEN_API_KEY", None)
            if single_key:
                api_keys = [single_key]
        
        if not api_keys:
            raise ValueError(
                "未找到 API Keys！请设置环境变量：\n"
                "  - QIANWEN_API_KEYS (逗号分隔的多个keys)\n"
                "  或 QIANWEN_API_KEY_0, QIANWEN_API_KEY_1, ... (多个环境变量)\n"
                "  或 QIANWEN_API_KEY (单个key)\n"
                "详见 .env.example 文件或 API_KEY_SETUP.md"
            )
        
        return api_keys
    
    @classmethod
    def _get_api_keys(cls) -> list:
        """延迟加载 API keys（首次访问时从环境变量读取）"""
        if cls._API_KEYS is None:
            cls._API_KEYS = cls._load_api_keys()
        return cls._API_KEYS
    
    # 北京地域base_url
    BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    
    # 模型名称
    MODEL = "qwen-plus"
    
    def __init__(self, api_key_index: int = 0):
        """
        初始化千问服务
        
        Args:
            api_key_index: API key的索引（0-2），用于为不同玩家分配不同的key
        """
        api_keys = self._get_api_keys()
        self.api_key_index = api_key_index % len(api_keys)
        self.api_key = api_keys[self.api_key_index]
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.BASE_URL
        )
        
        self.model = self.MODEL
        logger.info(f"初始化千问服务，使用API key索引: {self.api_key_index}")
    
    async def chat_completion(self, messages: List[Dict[str, str]], 
                            temperature: float = 0.7, 
                            max_tokens: int = 2000) -> str:
        """
        发送聊天请求
        
        Args:
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}]
            temperature: 温度参数
            max_tokens: 最大token数
        
        Returns:
            响应内容
        """
        try:
            # 确保messages格式正确
            formatted_messages = []
            for msg in messages:
                if isinstance(msg, dict):
                    formatted_messages.append({
                        "role": msg.get("role", "user"),
                        "content": msg.get("content", "")
                    })
                else:
                    # 如果是对象，尝试获取属性
                    formatted_messages.append({
                        "role": getattr(msg, "role", "user"),
                        "content": getattr(msg, "content", "")
                    })
            
            # 调用API
            # 注意：OpenAI client的create方法是同步的，但在实际使用中可以直接调用
            # 如果遇到阻塞问题，可以考虑使用asyncio.to_thread包装
            response = self.client.chat.completions.create(
                model=self.model,
                messages=formatted_messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=False
            )
            
            content = response.choices[0].message.content
            return content if content is not None else ""
        
        except Exception as e:
            traceback.print_exc()
            logger.error(f"调用千问API失败: {str(e)}")
            raise


# 全局API key分配器
class APIKeyManager:
    """API Key管理器 - 为不同玩家分配不同的key"""
    
    @staticmethod
    def get_key_for_player(player_id: int) -> int:
        """
        为玩家分配API key索引
        
        Args:
            player_id: 玩家ID (1-N)
        
        Returns:
            API key索引
        """
        # 从环境变量加载 API keys
        api_keys = QianwenService._get_api_keys()
        # 简单循环分配：Player 1-3用key 0, Player 4-6用key 1, ...
        return (player_id - 1) % len(api_keys)

