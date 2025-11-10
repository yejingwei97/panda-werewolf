"""
模型管理器
负责模型配置管理和玩家-模型分配
"""
import os
from typing import Dict, List, Optional
from enum import Enum
from panda_common.logger_config import logger
from panda_werewolf.config import get_config
from .base_llm_service import BaseLLMService, ModelConfig, ModelProvider
from .qianwen_service import QianwenService
from .deepseek_service import DeepSeekService
from .api_key_manager import APIKeyLoader, ServiceAPIKeys


class ModelManager:
    """
    模型管理器
    
    功能：
    1. 管理可用的模型配置
    2. 为玩家分配模型
    3. 创建 LLM 服务实例
    """
    
    def __init__(self):
        """初始化模型管理器"""
        self._available_models: Dict[str, ModelConfig] = {}
        self._player_model_mapping: Dict[int, str] = {}  # player_id -> model_key
        self._load_models_from_env()
    
    def _load_models_from_env(self):
        """从环境变量加载模型配置"""
        logger.info("从环境变量加载模型配置...")
        
        # 1. 加载千问模型
        self._load_qianwen_models()
        
        # 2. 加载 DeepSeek 模型
        self._load_deepseek_models()
        
        # 3. 加载其他模型（未来扩展）
        # self._load_claude_models()
        # self._load_openai_models()
        
        logger.info(f"共加载了 {len(self._available_models)} 个模型配置")
        for key, config in self._available_models.items():
            logger.info(f"  - {key}: {config}")
    
    def _load_qianwen_models(self):
        """加载千问模型（使用统一配置）"""
        config = get_config()
        api_keys = config.api_keys.qianwen_keys
        
        if not api_keys:
            # 向后兼容：如果没有从统一配置加载到，尝试从环境变量加载
            api_keys = APIKeyLoader.load_api_keys(ServiceAPIKeys.QIANWEN, required=False)
        
        if not api_keys:
            return
        
        # 从统一配置读取模型参数
        model_settings = config.model_settings
        default_temperature = model_settings.qianwen_temperature
        default_model = model_settings.qianwen_model
        default_base_url = model_settings.qianwen_base_url
        
        # 创建配置
        for i, api_key in enumerate(api_keys):
            model_key = f"qianwen_{i}" if i > 0 else "qianwen"
            # 尝试读取索引特定的temperature（向后兼容）
            temperature = default_temperature
            try:
                indexed_temp = os.getenv(f"QIANWEN_TEMPERATURE_{i}")
                if indexed_temp:
                    temperature = float(indexed_temp)
            except (ValueError, TypeError):
                pass  # 使用默认值
            
            model_config = QianwenService.create_qianwen_config(
                api_key=api_key,
                model=default_model,
                temperature=temperature,
                base_url=default_base_url
            )
            self._available_models[model_key] = model_config
            logger.info(f"加载千问模型配置: {model_key} (temperature={temperature})")
    
    def _load_deepseek_models(self):
        """加载 DeepSeek 模型（使用统一配置）"""
        config = get_config()
        deepseek_keys = config.api_keys.deepseek_keys
        
        if not deepseek_keys:
            # 向后兼容：如果没有从统一配置加载到，尝试从环境变量加载
            deepseek_keys = APIKeyLoader.load_api_keys(ServiceAPIKeys.DEEPSEEK, required=False)
        
        # 从统一配置读取模型参数
        model_settings = config.model_settings
        default_deepseek_temp = model_settings.deepseek_chat_temperature
        default_model = model_settings.deepseek_chat_model
        default_base_url = model_settings.deepseek_chat_base_url
        
        if deepseek_keys:
            # 为每个 key 创建一个 DeepSeek Chat 配置
            for i, api_key in enumerate(deepseek_keys):
                model_key = f"deepseek_chat_{i}" if i > 0 else "deepseek_chat"
                # 尝试读取索引特定的temperature（向后兼容）
                temperature = default_deepseek_temp
                try:
                    indexed_temp = os.getenv(f"DEEPSEEK_TEMPERATURE_{i}")
                    if indexed_temp:
                        temperature = float(indexed_temp)
                except (ValueError, TypeError):
                    pass  # 使用默认值
                
                model_config = DeepSeekService.create_deepseek_chat_config(
                    api_key=api_key,
                    temperature=temperature,
                    base_url=default_base_url,
                    model=default_model
                )
                self._available_models[model_key] = model_config
                logger.info(f"加载 DeepSeek Chat 模型配置: {model_key} (temperature={temperature})")
        
        # 加载 DeepSeek-Reasoner（可以使用单独的 key，或使用相同的 key）
        reasoner_keys = config.api_keys.deepseek_reasoner_keys
        
        if not reasoner_keys:
            # 向后兼容：如果没有从统一配置加载到，尝试从环境变量加载
            reasoner_keys = APIKeyLoader.load_api_keys(ServiceAPIKeys.DEEPSEEK_REASONER, required=False)
        
        # 如果没有单独的 reasoner keys，使用 deepseek 的 keys
        if not reasoner_keys:
            reasoner_keys = deepseek_keys
        
        if reasoner_keys:
            # 从统一配置读取 Reasoner 参数
            reasoner_model = model_settings.deepseek_reasoner_model
            reasoner_base_url = model_settings.deepseek_reasoner_base_url
            reasoner_temperature = model_settings.deepseek_reasoner_temperature  # 固定为 1.0
            
            # 为每个 key 创建一个 Reasoner 配置
            for i, api_key in enumerate(reasoner_keys):
                model_key = f"deepseek_reasoner_{i}" if i > 0 else "deepseek_reasoner"
                model_config = DeepSeekService.create_deepseek_reasoner_config(
                    api_key=api_key,
                    base_url=reasoner_base_url,
                    model=reasoner_model
                )
                self._available_models[model_key] = model_config
                logger.info(f"加载 DeepSeek-Reasoner 模型配置: {model_key} (temperature={reasoner_temperature}, 固定)")
    
    def register_model(self, model_key: str, config: ModelConfig):
        """
        手动注册模型配置
        
        Args:
            model_key: 模型标识（唯一）
            config: 模型配置
        """
        self._available_models[model_key] = config
        logger.info(f"注册模型: {model_key} -> {config}")
    
    def get_available_models(self) -> Dict[str, ModelConfig]:
        """获取所有可用模型"""
        return self._available_models.copy()
    
    def assign_model_to_player(self, player_id: int, model_key: str):
        """
        为玩家分配模型
        
        Args:
            player_id: 玩家ID
            model_key: 模型标识
        
        Raises:
            ValueError: 如果模型不存在
        """
        if model_key not in self._available_models:
            available = ', '.join(self._available_models.keys())
            raise ValueError(
                f"模型 '{model_key}' 不存在。"
                f"可用模型: {available}"
            )
        
        self._player_model_mapping[player_id] = model_key
        logger.info(f"玩家 {player_id} 分配模型: {model_key}")
    
    def auto_assign_models(self, player_ids: List[int]):
        """
        自动为玩家分配模型（使用轮询分配策略）
        
        Args:
            player_ids: 玩家ID列表
        """
        if not self._available_models:
            raise ValueError("没有可用的模型配置")
        
        model_keys = list(self._available_models.keys())
        
        # 轮询分配：按玩家顺序循环使用可用模型
        for i, player_id in enumerate(player_ids):
            model_key = model_keys[i % len(model_keys)]
            self.assign_model_to_player(player_id, model_key)
    
    def get_player_model(self, player_id: int) -> Optional[str]:
        """获取玩家分配的模型"""
        return self._player_model_mapping.get(player_id)
    
    def create_service(self, player_id: int) -> BaseLLMService:
        """
        为玩家创建 LLM 服务实例
        
        Args:
            player_id: 玩家ID
        
        Returns:
            LLM 服务实例
        
        Raises:
            ValueError: 如果玩家没有分配模型或模型不存在
        """
        model_key = self._player_model_mapping.get(player_id)
        
        if not model_key:
            # 如果没有分配，使用默认模型
            if not self._available_models:
                raise ValueError("没有可用的模型配置")
            model_key = list(self._available_models.keys())[0]
            logger.warning(
                f"玩家 {player_id} 没有分配模型，使用默认模型: {model_key}"
            )
            self.assign_model_to_player(player_id, model_key)
        
        return self.create_service_with_model(player_id, model_key)
    
    def create_service_with_model(self, player_id: int, model_key: str) -> BaseLLMService:
        """
        使用指定的模型为玩家创建 LLM 服务实例
        
        Args:
            player_id: 玩家ID
            model_key: 模型键名
        
        Returns:
            LLM 服务实例
        
        Raises:
            ValueError: 如果模型配置不存在
        """
        config = self._available_models.get(model_key)
        if not config:
            raise ValueError(f"模型配置不存在: {model_key}")
        
        # 根据提供商创建对应的服务
        if config.provider in [ModelProvider.QIANWEN]:
            return QianwenService(config)
        elif config.provider in [ModelProvider.DEEPSEEK, ModelProvider.DEEPSEEK_REASONER]:
            return DeepSeekService(config)
        else:
            raise ValueError(f"不支持的模型提供商: {config.provider}")
    
    def get_model_summary(self) -> str:
        """获取模型配置摘要（用于日志）"""
        lines = ["模型配置摘要:"]
        lines.append(f"  可用模型数: {len(self._available_models)}")
        for key, config in self._available_models.items():
            lines.append(f"    - {key}: {config.provider.value}/{config.model_name}")
        lines.append(f"  已分配玩家数: {len(self._player_model_mapping)}")
        for player_id, model_key in sorted(self._player_model_mapping.items()):
            config = self._available_models[model_key]
            lines.append(
                f"    - 玩家{player_id}: {model_key} "
                f"({config.provider.value}/{config.model_name})"
            )
        return "\n".join(lines)


# 全局模型管理器实例
_global_model_manager: Optional[ModelManager] = None


def get_model_manager() -> ModelManager:
    """获取全局模型管理器实例（单例）"""
    global _global_model_manager
    if _global_model_manager is None:
        _global_model_manager = ModelManager()
    return _global_model_manager


def reset_model_manager():
    """重置全局模型管理器（用于测试）"""
    global _global_model_manager
    _global_model_manager = None

