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
    
    # API Keys池（9个玩家，可以循环使用）
    API_KEYS = [
        "sk-2f3f1f3b04ef4e76ad6501348e1cd5d3",
        "sk-ce5c439bab084c319806015f21714a73",
        "sk-2b8f6909a3154fe7932b026e10e0c532",
        "sk-c818ea6ed80b44e9882fd668b2c755cd",
        "sk-7a96ba155e2e400bacbdb0906a57f21e",
        "sk-7c3fc2e0ff624e1fb4291e2757bf60f7",
        "sk-58a8c9683e964e3e9b2704d6c2eb4b30"
    ]
    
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
        self.api_key_index = api_key_index % len(self.API_KEYS)
        self.api_key = self.API_KEYS[self.api_key_index]
        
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
    
    API_KEYS = QianwenService.API_KEYS
    
    @staticmethod
    def get_key_for_player(player_id: int) -> int:
        """
        为玩家分配API key索引
        
        Args:
            player_id: 玩家ID (1-9)
        
        Returns:
            API key索引 (0-2)
        """
        # 简单循环分配：Player 1-3用key 0, Player 4-6用key 1, Player 7-9用key 2
        return (player_id - 1) % len(APIKeyManager.API_KEYS)

