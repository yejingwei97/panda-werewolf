"""
DeepSeek 模型服务
支持 DeepSeek 和 DeepSeek-Reasoner
"""
import os
from openai import OpenAI
from typing import List, Dict, Any, Optional
import traceback
from panda_common.logger_config import logger
from .base_llm_service import BaseLLMService, ModelConfig, ModelProvider
from .api_key_manager import APIKeyLoader, ServiceAPIKeys
from panda_werewolf.config import get_config


class DeepSeekService(BaseLLMService):
    """DeepSeek 模型服务"""
    
    # API Keys池（延迟加载，从环境变量读取）
    _API_KEYS = None
    _REASONER_API_KEYS = None
    
    @classmethod
    def _get_base_url(cls) -> str:
        """从配置获取 base_url（用于 Chat）"""
        config = get_config()
        return config.model_settings.deepseek_chat_base_url
    
    @classmethod
    def _get_reasoner_base_url(cls) -> str:
        """从配置获取 base_url（用于 Reasoner）"""
        config = get_config()
        return config.model_settings.deepseek_reasoner_base_url
    
    # 模型名称映射
    MODELS = {
        "deepseek-chat": "deepseek-chat",          # DeepSeek Chat
        "deepseek-reasoner": "deepseek-reasoner",  # DeepSeek Reasoner (R1)
    }
    
    @classmethod
    def _load_api_keys(cls) -> List[str]:
        """从环境变量加载 DeepSeek API Keys"""
        return APIKeyLoader.load_api_keys(ServiceAPIKeys.DEEPSEEK, required=False)
    
    @classmethod
    def _load_reasoner_api_keys(cls) -> List[str]:
        """
        从环境变量加载 DeepSeek-Reasoner API Keys
        如果没有单独配置，则使用 DEEPSEEK 的 keys
        """
        keys = APIKeyLoader.load_api_keys(ServiceAPIKeys.DEEPSEEK_REASONER, required=False)
        if not keys:
            # 如果没有单独的 reasoner keys，使用 deepseek 的 keys
            keys = cls._get_api_keys()
        return keys
    
    @classmethod
    def _get_api_keys(cls) -> List[str]:
        """延迟加载 API keys（首次访问时从环境变量读取）"""
        if cls._API_KEYS is None:
            cls._API_KEYS = cls._load_api_keys()
        return cls._API_KEYS
    
    @classmethod
    def _get_reasoner_api_keys(cls) -> List[str]:
        """延迟加载 Reasoner API keys"""
        if cls._REASONER_API_KEYS is None:
            cls._REASONER_API_KEYS = cls._load_reasoner_api_keys()
        return cls._REASONER_API_KEYS
    
    def __init__(self, config: Optional[ModelConfig] = None, api_key_index: int = 0):
        """
        初始化 DeepSeek 服务
        
        Args:
            config: 模型配置（可选，用于新架构）
            api_key_index: API key的索引（用于旧架构的向后兼容）
        """
        # 如果没有提供 config，使用旧的方式创建（向后兼容）
        if config is None:
            api_keys = self._get_api_keys()
            if not api_keys:
                raise ValueError(
                    "未找到 DeepSeek API Keys！请设置环境变量 DEEPSEEK_API_KEYS 或 DEEPSEEK_API_KEY\n"
                    "详见 API_KEY_SETUP.md"
                )
            
            self.api_key_index = api_key_index % len(api_keys)
            api_key = api_keys[self.api_key_index]
            
            config_obj = get_config()
            config = ModelConfig(
                provider=ModelProvider.DEEPSEEK,
                model_name=config_obj.model_settings.deepseek_chat_model,
                api_key=api_key,
                base_url=self._get_base_url()
            )
            logger.info(f"初始化 DeepSeek 服务（兼容模式），使用API key索引: {self.api_key_index}")
        else:
            self.api_key_index = None
            logger.info(f"初始化 DeepSeek 服务（新架构）: model={config.model_name}")
        
        super().__init__(config)
        
        if not config.api_key:
            raise ValueError("DeepSeek 服务需要 API Key")
        
        # 设置 base_url
        base_url = config.base_url or self._get_base_url()
        
        # 创建 OpenAI 客户端（DeepSeek API 兼容 OpenAI）
        self._client = OpenAI(
            api_key=config.api_key,
            base_url=base_url
        )
        
        logger.info(
            f"初始化 DeepSeek 服务: "
            f"model={config.model_name}, "
            f"provider={config.provider.value}"
        )
    
    def _get_all_available_keys(self) -> List[str]:
        """获取所有可用的 API keys"""
        if self.config.model_name == "deepseek-reasoner":
            return self._get_reasoner_api_keys()
        else:
            return self._get_api_keys()
    
    def _try_with_key(self, api_key: str, messages: List[Dict[str, str]], 
                     temperature: float, max_tokens: int, **kwargs) -> str:
        """
        使用指定的 API key 尝试调用 API
        
        Returns:
            API 响应内容
        
        Raises:
            Exception: 如果调用失败
        """
        # 创建临时客户端
        temp_client = OpenAI(
            api_key=api_key,
            base_url=self.config.base_url or self.BASE_URL
        )
        
        # 调用 API
        response = temp_client.chat.completions.create(
            model=self.config.model_name,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=False,
            **kwargs
        )
        
        # 提取内容
        content = response.choices[0].message.content
        
        # 对于 DeepSeek-Reasoner，可能包含推理过程
        # 格式：<think>推理过程</think>\n最终答案
        if self.config.model_name == "deepseek-reasoner":
            # 提取最终答案（移除推理标签）
            import re
            # 移除 <think>...</think> 标签
            content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL)
            content = content.strip()
        
        return content if content is not None else ""
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        DeepSeek 聊天补全
        
        如果遇到认证错误，会自动尝试其他可用的 API keys
        
        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大token数
            **kwargs: 其他参数
        
        Returns:
            响应内容
        """
        # 格式化消息
        formatted_messages = self._format_messages(messages)
        
        # 获取参数
        temp = self._get_temperature(temperature)
        max_tok = self._get_max_tokens(max_tokens)
        
        # 对于 DeepSeek-Reasoner，调整参数
        if self.config.model_name == "deepseek-reasoner":
            # Reasoner 模型特殊处理
            # 1. temperature 必须为 1.0 或不设置
            temp = 1.0
            # 2. max_tokens 建议更大（推理链会很长）
            if max_tok < 4000:
                max_tok = 4000
            
            logger.info(
                f"使用 DeepSeek-Reasoner: "
                f"temperature={temp}, max_tokens={max_tok}"
            )
        
        # 获取所有可用的 API keys
        all_keys = self._get_all_available_keys()
        if not all_keys:
            raise ValueError(
                "未找到 DeepSeek API Keys！请设置环境变量 DEEPSEEK_API_KEYS 或 DEEPSEEK_API_KEY\n"
                "详见 API_KEY_SETUP.md"
            )
        
        # 找到当前使用的 key 在列表中的位置
        current_key = self.config.api_key
        try:
            start_index = all_keys.index(current_key)
        except ValueError:
            # 如果当前 key 不在列表中，从第一个开始
            start_index = 0
        
        # 尝试所有 keys（从当前 key 开始，循环到列表末尾，再从头开始）
        tried_keys = []
        last_error = None
        
        for i in range(len(all_keys)):
            key_index = (start_index + i) % len(all_keys)
            api_key = all_keys[key_index]
            
            # 如果已经尝试过这个 key，跳过（避免无限循环）
            if api_key in tried_keys:
                continue
            
            tried_keys.append(api_key)
            api_key_suffix = api_key[-4:] if len(api_key) > 4 else "****"
            
            try:
                logger.debug(f"尝试使用 API Key (后缀: ****{api_key_suffix})")
                content = self._try_with_key(api_key, formatted_messages, temp, max_tok, **kwargs)
                
                # 如果成功，更新当前配置和客户端
                if api_key != current_key:
                    logger.info(
                        f"✅ API Key 轮换成功！"
                        f"从 ****{current_key[-4:] if len(current_key) > 4 else '****'} "
                        f"切换到 ****{api_key_suffix}"
                    )
                    self.config.api_key = api_key
                    self._client = OpenAI(
                        api_key=api_key,
                        base_url=self.config.base_url or self.BASE_URL
                    )
                
                return content
            
            except Exception as e:
                error_str = str(e)
                last_error = e
                
                # 如果是认证错误，继续尝试下一个 key
                if "401" in error_str or "Authentication" in error_str or "authentication_error" in error_str:
                    logger.warning(
                        f"⚠️  API Key (后缀: ****{api_key_suffix}) 认证失败，"
                        f"尝试下一个 key..."
                    )
                    continue
                else:
                    # 其他错误，直接抛出
                    traceback.print_exc()
                    logger.error(f"调用 DeepSeek API 失败: {error_str}")
                    raise
        
        # 所有 keys 都失败了
        failed_key_suffixes = [k[-4:] if len(k) > 4 else "****" for k in tried_keys]
        error_msg = (
            f"❌ DeepSeek API 认证失败！已尝试所有 {len(tried_keys)} 个 API Keys\n"
            f"   尝试的 Keys 后缀: {', '.join([f'****{s}' for s in failed_key_suffixes])}\n"
            f"   模型: {self.config.model_name}\n\n"
            f"🔧 解决方案：\n"
            f"   1. 检查所有 API Keys 是否正确（没有多余空格）\n"
            f"   2. 访问 https://platform.deepseek.com/ 确认 Keys 是否有效\n"
            f"   3. 检查账户是否有余额/配额\n"
            f"   4. 如果 Keys 已过期，请生成新的 Keys 并更新 .env 文件\n\n"
            f"📖 详细配置说明请查看: API_KEY_SETUP.md"
        )
        logger.error(error_msg)
        traceback.print_exc()
        raise ValueError(error_msg) from last_error
    
    def _format_messages(self, messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """格式化消息"""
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
        return formatted_messages
    
    def get_provider_name(self) -> str:
        """获取提供商名称"""
        return "DeepSeek"
    
    @classmethod
    def create_deepseek_chat_config(
        cls,
        api_key: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None
    ) -> ModelConfig:
        """创建 DeepSeek Chat 配置"""
        config_obj = get_config()
        if model is None:
            model = config_obj.model_settings.deepseek_chat_model
        if temperature is None:
            temperature = config_obj.model_settings.deepseek_chat_temperature
        if max_tokens is None:
            max_tokens = config_obj.model_settings.deepseek_chat_max_tokens
        if base_url is None:
            base_url = cls._get_base_url()
        return ModelConfig(
            provider=ModelProvider.DEEPSEEK,
            model_name=model,
            api_key=api_key,
            base_url=base_url,
            temperature=temperature,
            max_tokens=max_tokens
        )
    
    @classmethod
    def create_deepseek_reasoner_config(
        cls,
        api_key: str,
        max_tokens: int = 8000,
        base_url: Optional[str] = None,
        model: Optional[str] = None
    ) -> ModelConfig:
        """
        创建 DeepSeek-Reasoner 配置
        
        注意：DeepSeek-Reasoner 的 temperature 必须为 1.0
        """
        config_obj = get_config()
        if model is None:
            model = config_obj.model_settings.deepseek_reasoner_model
        if max_tokens is None:
            max_tokens = config_obj.model_settings.deepseek_reasoner_max_tokens
        if base_url is None:
            base_url = cls._get_reasoner_base_url()
        return ModelConfig(
            provider=ModelProvider.DEEPSEEK_REASONER,
            model_name=model,
            api_key=api_key,
            base_url=base_url,
            temperature=1.0,  # Reasoner 固定为 1.0
            max_tokens=max_tokens
        )

