"""
模型客户端工厂函数
提供简洁的接口来创建和配置模型客户端，通过环境变量管理 API Key 和服务地址
"""
import os
from typing import Optional
from panda_common.logger_config import logger
from .base_llm_service import BaseLLMService, ModelConfig, ModelProvider
from .qianwen_service import QianwenService
from .deepseek_service import DeepSeekService
from .api_key_manager import APIKeyLoader, ServiceAPIKeys
from panda_werewolf.config import get_config


def create_qianwen_client(
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    base_url: Optional[str] = None,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None
) -> QianwenService:
    """
    创建并配置千问模型客户端
    
    Args:
        api_key: API密钥（如果为None，从环境变量读取）
        model: 模型名称（如果为None，从环境变量或配置读取）
        base_url: API基础URL（如果为None，从环境变量或配置读取）
        temperature: 温度参数（如果为None，从配置读取）
        max_tokens: 最大token数（如果为None，从配置读取）
    
    Returns:
        配置好的千问服务实例
    
    Example:
        >>> service = create_qianwen_client()
        >>> # 或使用自定义配置
        >>> service = create_qianwen_client(
        ...     api_key=os.getenv("QIANWEN_API_KEY"),
        ...     model="qwen-turbo"
        ... )
    """
    config_obj = get_config()
    
    # 从环境变量或参数获取 API Key
    if api_key is None:
        api_keys = APIKeyLoader.load_api_keys(ServiceAPIKeys.QIANWEN, required=False)
        if not api_keys:
            raise ValueError(
                "未找到千问 API Key！请设置环境变量 QIANWEN_API_KEYS 或 QIANWEN_API_KEY\n"
                "详见 API_KEY_SETUP.md"
            )
        api_key = api_keys[0]
    
    # 从环境变量或配置获取其他参数
    if model is None:
        model = os.getenv("QIANWEN_MODEL", config_obj.model_settings.qianwen_model)
    
    if base_url is None:
        base_url = os.getenv("QIANWEN_BASE_URL", config_obj.model_settings.qianwen_base_url)
    
    if temperature is None:
        temp_str = os.getenv("QIANWEN_TEMPERATURE")
        temperature = float(temp_str) if temp_str else config_obj.model_settings.qianwen_temperature
    
    if max_tokens is None:
        max_tok_str = os.getenv("QIANWEN_MAX_TOKENS")
        max_tokens = int(max_tok_str) if max_tok_str else config_obj.model_settings.qianwen_max_tokens
    
    # 创建配置
    config = QianwenService.create_qianwen_config(
        api_key=api_key,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        base_url=base_url
    )
    
    logger.info(f"创建千问客户端: model={model}, base_url={base_url}")
    return QianwenService(config)


def create_deepseek_client(
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    base_url: Optional[str] = None,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None
) -> DeepSeekService:
    """
    创建并配置 DeepSeek 模型客户端
    
    Args:
        api_key: API密钥（如果为None，从环境变量读取）
        model: 模型名称（如果为None，从环境变量或配置读取）
        base_url: API基础URL（如果为None，从环境变量或配置读取）
        temperature: 温度参数（如果为None，从配置读取）
        max_tokens: 最大token数（如果为None，从配置读取）
    
    Returns:
        配置好的 DeepSeek 服务实例
    
    Example:
        >>> service = create_deepseek_client()
        >>> # 或使用自定义配置
        >>> service = create_deepseek_client(
        ...     api_key=os.getenv("DEEPSEEK_API_KEY"),
        ...     model="deepseek-chat"
        ... )
    """
    config_obj = get_config()
    
    # 从环境变量或参数获取 API Key
    if api_key is None:
        api_keys = APIKeyLoader.load_api_keys(ServiceAPIKeys.DEEPSEEK, required=False)
        if not api_keys:
            raise ValueError(
                "未找到 DeepSeek API Key！请设置环境变量 DEEPSEEK_API_KEYS 或 DEEPSEEK_API_KEY\n"
                "详见 API_KEY_SETUP.md"
            )
        api_key = api_keys[0]
    
    # 从环境变量或配置获取其他参数
    if model is None:
        model = os.getenv("DEEPSEEK_MODEL", config_obj.model_settings.deepseek_chat_model)
    
    if base_url is None:
        base_url = os.getenv("DEEPSEEK_BASE_URL", config_obj.model_settings.deepseek_chat_base_url)
    
    if temperature is None:
        temp_str = os.getenv("DEEPSEEK_TEMPERATURE")
        temperature = float(temp_str) if temp_str else config_obj.model_settings.deepseek_chat_temperature
    
    if max_tokens is None:
        max_tok_str = os.getenv("DEEPSEEK_MAX_TOKENS")
        max_tokens = int(max_tok_str) if max_tok_str else config_obj.model_settings.deepseek_chat_max_tokens
    
    # 创建配置
    config = DeepSeekService.create_deepseek_chat_config(
        api_key=api_key,
        model=model,
        temperature=temperature,
        base_url=base_url,
        max_tokens=max_tokens
    )
    
    logger.info(f"创建 DeepSeek 客户端: model={model}, base_url={base_url}")
    return DeepSeekService(config)


def create_deepseek_reasoner_client(
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    base_url: Optional[str] = None,
    max_tokens: Optional[int] = None
) -> DeepSeekService:
    """
    创建并配置 DeepSeek-Reasoner 模型客户端
    
    注意：DeepSeek-Reasoner 的 temperature 固定为 1.0
    
    Args:
        api_key: API密钥（如果为None，从环境变量读取）
        model: 模型名称（如果为None，从环境变量或配置读取）
        base_url: API基础URL（如果为None，从环境变量或配置读取）
        max_tokens: 最大token数（如果为None，从配置读取，默认8000）
    
    Returns:
        配置好的 DeepSeek-Reasoner 服务实例
    
    Example:
        >>> service = create_deepseek_reasoner_client()
        >>> # 或使用自定义配置
        >>> service = create_deepseek_reasoner_client(
        ...     api_key=os.getenv("DEEPSEEK_REASONER_API_KEY"),
        ...     model="deepseek-reasoner"
        ... )
    """
    config_obj = get_config()
    
    # 从环境变量或参数获取 API Key
    if api_key is None:
        # 优先尝试读取专门的 reasoner keys
        api_keys = APIKeyLoader.load_api_keys(ServiceAPIKeys.DEEPSEEK_REASONER, required=False)
        # 如果没有，使用 deepseek 的 keys
        if not api_keys:
            api_keys = APIKeyLoader.load_api_keys(ServiceAPIKeys.DEEPSEEK, required=False)
        if not api_keys:
            raise ValueError(
                "未找到 DeepSeek-Reasoner API Key！请设置环境变量 "
                "DEEPSEEK_REASONER_API_KEYS 或 DEEPSEEK_API_KEYS\n"
                "详见 API_KEY_SETUP.md"
            )
        api_key = api_keys[0]
    
    # 从环境变量或配置获取其他参数
    if model is None:
        model = os.getenv("DEEPSEEK_REASONER_MODEL", config_obj.model_settings.deepseek_reasoner_model)
    
    if base_url is None:
        base_url = os.getenv(
            "DEEPSEEK_REASONER_BASE_URL",
            config_obj.model_settings.deepseek_reasoner_base_url
        )
    
    if max_tokens is None:
        max_tok_str = os.getenv("DEEPSEEK_REASONER_MAX_TOKENS")
        max_tokens = int(max_tok_str) if max_tok_str else config_obj.model_settings.deepseek_reasoner_max_tokens
    
    # 创建配置（temperature 固定为 1.0）
    config = DeepSeekService.create_deepseek_reasoner_config(
        api_key=api_key,
        model=model,
        base_url=base_url,
        max_tokens=max_tokens
    )
    
    logger.info(f"创建 DeepSeek-Reasoner 客户端: model={model}, base_url={base_url}")
    return DeepSeekService(config)


def create_model_client(
    provider: str,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    base_url: Optional[str] = None,
    **kwargs
) -> BaseLLMService:
    """
    通用的模型客户端创建函数
    
    根据提供商名称自动选择合适的工厂函数
    
    Args:
        provider: 模型提供商名称（"qianwen", "deepseek", "deepseek-reasoner"）
        api_key: API密钥（如果为None，从环境变量读取）
        model: 模型名称（如果为None，从环境变量或配置读取）
        base_url: API基础URL（如果为None，从环境变量或配置读取）
        **kwargs: 其他模型特定参数（如 temperature, max_tokens）
    
    Returns:
        配置好的模型服务实例
    
    Example:
        >>> # 使用环境变量
        >>> service = create_model_client("deepseek")
        >>> 
        >>> # 使用自定义配置
        >>> service = create_model_client(
        ...     provider="qianwen",
        ...     api_key=os.getenv("QIANWEN_API_KEY"),
        ...     model="qwen-turbo",
        ...     temperature=0.8
        ... )
    """
    provider_lower = provider.lower().strip()
    
    if provider_lower in ["qianwen", "qwen"]:
        return create_qianwen_client(
            api_key=api_key,
            model=model,
            base_url=base_url,
            temperature=kwargs.get("temperature"),
            max_tokens=kwargs.get("max_tokens")
        )
    elif provider_lower in ["deepseek", "deepseek-chat"]:
        return create_deepseek_client(
            api_key=api_key,
            model=model,
            base_url=base_url,
            temperature=kwargs.get("temperature"),
            max_tokens=kwargs.get("max_tokens")
        )
    elif provider_lower in ["deepseek-reasoner", "deepseek_reasoner", "reasoner"]:
        return create_deepseek_reasoner_client(
            api_key=api_key,
            model=model,
            base_url=base_url,
            max_tokens=kwargs.get("max_tokens")
        )
    else:
        raise ValueError(
            f"不支持的模型提供商: {provider}\n"
            f"支持的提供商: qianwen, deepseek, deepseek-reasoner"
        )

