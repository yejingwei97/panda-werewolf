"""
阿里云千问模型服务
"""
import os
from openai import OpenAI
from typing import List, Dict, Any, Optional
import traceback
from panda_common.logger_config import logger
from .base_llm_service import BaseLLMService, ModelConfig, ModelProvider
from .api_key_manager import APIKeyLoader, ServiceAPIKeys
from panda_werewolf.config import get_config


class QianwenService(BaseLLMService):
    """阿里云千问模型服务"""
    
    # API Keys池（延迟加载，从环境变量读取）
    _API_KEYS = None
    
    @classmethod
    def _load_api_keys(cls) -> list:
        """
        从环境变量加载 API Keys（使用统一的配置加载器）
        
        Returns:
            API keys 列表
        """
        return APIKeyLoader.load_api_keys(ServiceAPIKeys.QIANWEN, required=True)
    
    @classmethod
    def _get_api_keys(cls) -> list:
        """延迟加载 API keys（首次访问时从环境变量读取）"""
        if cls._API_KEYS is None:
            cls._API_KEYS = cls._load_api_keys()
        return cls._API_KEYS
    
    @classmethod
    def _get_base_url(cls) -> str:
        """从配置获取 base_url"""
        config = get_config()
        return config.model_settings.qianwen_base_url
    
    @classmethod
    def _get_model(cls) -> str:
        """从配置获取模型名称"""
        config = get_config()
        return config.model_settings.qianwen_model
    
    def __init__(self, config: Optional[ModelConfig] = None, api_key_index: int = 0):
        """
        初始化千问服务
        
        Args:
            config: 模型配置（可选，用于新架构）
            api_key_index: API key的索引（用于旧架构的向后兼容）
        """
        # 如果没有提供 config，使用旧的方式创建（向后兼容）
        if config is None:
            api_keys = self._get_api_keys()
            self.api_key_index = api_key_index % len(api_keys)
            api_key = api_keys[self.api_key_index]
            
            config = ModelConfig(
                provider=ModelProvider.QIANWEN,
                model_name=self._get_model(),
                api_key=api_key,
                base_url=self._get_base_url()
            )
            logger.info(f"初始化千问服务（兼容模式），使用API key索引: {self.api_key_index}")
        else:
            self.api_key_index = None
            logger.info(f"初始化千问服务（新架构）: model={config.model_name}")
        
        super().__init__(config)
        
        self._client = OpenAI(
            api_key=config.api_key,
            base_url=config.base_url or self._get_base_url()
        )
        
        self.model = config.model_name
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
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
            
            # 获取参数（使用传入值或配置的默认值）
            temp = self._get_temperature(temperature)
            max_tok = self._get_max_tokens(max_tokens)
            
            # 调用API
            response = self._client.chat.completions.create(
                model=self.model,
                messages=formatted_messages,
                temperature=temp,
                max_tokens=max_tok,
                stream=False,
                **kwargs
            )
            
            content = response.choices[0].message.content
            return content if content is not None else ""
        
        except Exception as e:
            traceback.print_exc()
            logger.error(f"调用千问API失败: {str(e)}")
            raise
    
    def get_provider_name(self) -> str:
        """获取提供商名称"""
        return "阿里云千问"
    
    @classmethod
    def create_qianwen_config(
        cls,
        api_key: str,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        base_url: Optional[str] = None
    ) -> ModelConfig:
        """创建千问配置"""
        config_obj = get_config()
        if model is None:
            model = config_obj.model_settings.qianwen_model
        if temperature is None:
            temperature = config_obj.model_settings.qianwen_temperature
        if max_tokens is None:
            max_tokens = config_obj.model_settings.qianwen_max_tokens
        if base_url is None:
            base_url = cls._get_base_url()
        return ModelConfig(
            provider=ModelProvider.QIANWEN,
            model_name=model,
            api_key=api_key,
            base_url=base_url,
            temperature=temperature,
            max_tokens=max_tokens
        )


# 全局API key分配器（向后兼容）
class APIKeyManager:
    """
    API Key管理器 - 为不同玩家分配不同的key
    
    注意：此类保留用于向后兼容，新代码请使用 api_key_manager.APIKeyLoader
    """
    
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

