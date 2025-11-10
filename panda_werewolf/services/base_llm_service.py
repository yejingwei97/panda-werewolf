"""
LLM 服务抽象基类
定义统一的接口，支持多种模型接入
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from enum import Enum


class ModelProvider(Enum):
    """模型提供商枚举"""
    QIANWEN = "qianwen"              # 阿里云千问
    DEEPSEEK = "deepseek"            # DeepSeek
    DEEPSEEK_REASONER = "deepseek-reasoner"  # DeepSeek Reasoner
    CLAUDE = "claude"                # Anthropic Claude
    OPENAI = "openai"                # OpenAI ChatGPT
    
    @classmethod
    def from_string(cls, value: str) -> 'ModelProvider':
        """从字符串创建枚举"""
        value_lower = value.lower().replace('-', '_').replace(' ', '_')
        for provider in cls:
            if provider.value.replace('-', '_') == value_lower:
                return provider
        raise ValueError(f"未知的模型提供商: {value}")


class ModelConfig:
    """模型配置"""
    
    def __init__(
        self,
        provider: ModelProvider,
        model_name: str,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ):
        """
        初始化模型配置
        
        Args:
            provider: 模型提供商
            model_name: 模型名称
            api_key: API密钥
            base_url: API基础URL
            temperature: 默认温度参数
            max_tokens: 默认最大token数
            **kwargs: 其他模型特定参数
        """
        self.provider = provider
        self.model_name = model_name
        self.api_key = api_key
        self.base_url = base_url
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.extra_params = kwargs
    
    def __repr__(self):
        return f"ModelConfig(provider={self.provider.value}, model={self.model_name})"


class BaseLLMService(ABC):
    """LLM服务抽象基类"""
    
    def __init__(self, config: ModelConfig):
        """
        初始化LLM服务
        
        Args:
            config: 模型配置
        """
        self.config = config
        self._client = None
    
    @abstractmethod
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        聊天补全接口
        
        Args:
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}]
            temperature: 温度参数（可选，使用配置的默认值）
            max_tokens: 最大token数（可选，使用配置的默认值）
            **kwargs: 其他模型特定参数
        
        Returns:
            响应内容
        """
        pass
    
    @abstractmethod
    def get_provider_name(self) -> str:
        """获取提供商名称"""
        pass
    
    def get_model_name(self) -> str:
        """获取模型名称"""
        return self.config.model_name
    
    def _get_temperature(self, temperature: Optional[float]) -> float:
        """获取温度参数（使用传入值或默认值）"""
        return temperature if temperature is not None else self.config.temperature
    
    def _get_max_tokens(self, max_tokens: Optional[int]) -> int:
        """获取最大token数（使用传入值或默认值）"""
        return max_tokens if max_tokens is not None else self.config.max_tokens

