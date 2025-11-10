"""
服务模块 - 多模型支持
"""
from .base_llm_service import BaseLLMService, ModelConfig, ModelProvider
from .qianwen_service import QianwenService
from .deepseek_service import DeepSeekService
from .model_manager import ModelManager, get_model_manager, reset_model_manager
from .llm_service import WerewolfLLMService
from .api_key_manager import APIKeyLoader, ServiceAPIKeys
from .model_factory import (
    create_qianwen_client,
    create_deepseek_client,
    create_deepseek_reasoner_client,
    create_model_client,
)

__all__ = [
    # 基础类
    'BaseLLMService',
    'ModelConfig',
    'ModelProvider',
    
    # 服务实现
    'QianwenService',
    'DeepSeekService',
    
    # 模型管理
    'ModelManager',
    'get_model_manager',
    'reset_model_manager',
    
    # 模型工厂函数
    'create_qianwen_client',
    'create_deepseek_client',
    'create_deepseek_reasoner_client',
    'create_model_client',
    
    # API Key 管理
    'APIKeyLoader',
    'ServiceAPIKeys',
    
    # 游戏服务
    'WerewolfLLMService',
]
