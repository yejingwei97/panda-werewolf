"""
LLM服务封装 - 支持千问模型
"""
import asyncio
from typing import List, Dict, Any
from panda_werewolf.services.qianwen_service import QianwenService, APIKeyManager


class WerewolfLLMService:
    """狼人杀游戏专用的LLM服务"""
    
    def __init__(self, player_id: int = None):
        """
        初始化LLM服务
        
        Args:
            player_id: 玩家ID，用于分配不同的API key
        """
        if player_id:
            key_index = APIKeyManager.get_key_for_player(player_id)
            self.llm_service = QianwenService(api_key_index=key_index)
        else:
            # 默认使用第一个key
            self.llm_service = QianwenService(api_key_index=0)
    
    async def generate_text(self, messages: List[Dict[str, str]], 
                           temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """
        生成文本
        
        Args:
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}]
            temperature: 温度参数
            max_tokens: 最大token数
        
        Returns:
            生成的文本
        """
        # 直接使用千问服务
        response = await self.llm_service.chat_completion(
            messages, 
            temperature=temperature, 
            max_tokens=max_tokens
        )
        return response
    
    async def generate_structured_response(self, prompt: str, 
                                          response_format: str = "text") -> str:
        """
        生成结构化响应
        
        Args:
            prompt: 提示词
            response_format: 响应格式（text/json）
        
        Returns:
            响应文本
        """
        messages = [{"role": "user", "content": prompt}]
        response = await self.generate_text(messages)
        
        if response_format == "json":
            # 尝试提取JSON部分
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json_match.group(0)
        
        return response
