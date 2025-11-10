"""
LLM服务封装 - 支持多种模型
"""
import asyncio
from typing import List, Dict, Any
from panda_werewolf.services.base_llm_service import BaseLLMService
from panda_werewolf.services.model_manager import get_model_manager
from panda_common.logger_config import logger


class WerewolfLLMService:
    """
    狼人杀游戏专用的LLM服务
    
    支持多种模型：千问、DeepSeek、DeepSeek-Reasoner 等
    """
    
    def __init__(self, player_id: int = None):
        """
        初始化LLM服务
        
        Args:
            player_id: 玩家ID，用于分配不同的模型
        """
        self.player_id = player_id
        
        # 使用模型管理器创建服务
        model_manager = get_model_manager()
        self.llm_service: BaseLLMService = model_manager.create_service(player_id)
        logger.info(
            f"玩家 {player_id} 使用模型: "
            f"{self.llm_service.get_provider_name()} / "
            f"{self.llm_service.get_model_name()}"
        )
    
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
        
        Raises:
            Exception: 如果API调用失败，直接抛出异常
        """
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
