"""
统一配置文件
集中管理所有配置项，包括 API Keys、模型参数、游戏设置等
"""
import os
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from panda_common.logger_config import logger


@dataclass
class APIKeysConfig:
    """API Keys 配置"""
    # 千问 API Keys
    qianwen_keys: List[str] = field(default_factory=list)
    
    # DeepSeek API Keys
    deepseek_keys: List[str] = field(default_factory=list)
    deepseek_reasoner_keys: List[str] = field(default_factory=list)
    
    # OpenAI API Keys (未来支持)
    openai_keys: List[str] = field(default_factory=list)
    
    # Claude API Keys (未来支持)
    claude_keys: List[str] = field(default_factory=list)


@dataclass
class ModelSettings:
    """模型配置参数"""
    # 千问配置
    qianwen_model: str = "qwen-plus"
    qianwen_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    qianwen_temperature: float = 0.7
    qianwen_max_tokens: int = 2000
    
    # DeepSeek Chat 配置
    deepseek_chat_model: str = "deepseek-chat"
    deepseek_chat_base_url: str = "https://api.deepseek.com"
    deepseek_chat_temperature: float = 0.7
    deepseek_chat_max_tokens: int = 2000
    
    # DeepSeek Reasoner 配置
    deepseek_reasoner_model: str = "deepseek-reasoner"
    deepseek_reasoner_base_url: str = "https://api.deepseek.com"
    deepseek_reasoner_temperature: float = 1.0  # Reasoner 固定为 1.0
    deepseek_reasoner_max_tokens: int = 2000


@dataclass
class BoardConfig:
    """游戏板型配置"""
    board_name: str  # 板型名称
    total_players: int  # 总玩家数
    good_count: int  # 好人数量
    evil_count: int  # 狼人数量
    roles: Dict[str, int]  # 角色配置 {"role_name": count}
    
    def get_role_list(self) -> List[str]:
        """获取角色列表（用于分配）"""
        role_list = []
        for role_name, count in self.roles.items():
            role_list.extend([role_name] * count)
        return role_list


# 预定义游戏板型
BOARD_CONFIGS = {
    "预女猎白+狼王": BoardConfig(
        board_name="预女猎白+狼王",
        total_players=12,
        good_count=8,
        evil_count=4,
        roles={
            "wolf_king": 1,    # 狼王
            "werewolf": 3,     # 普通狼人
            "seer": 1,         # 预言家
            "witch": 1,        # 女巫
            "hunter": 1,       # 猎人
            "idiot": 1,        # 白痴
            "villager": 4,     # 平民
        }
    ),
    "标准9人局": BoardConfig(
        board_name="标准9人局",
        total_players=9,
        good_count=6,
        evil_count=3,
        roles={
            "werewolf": 3,     # 狼人
            "seer": 1,         # 预言家
            "witch": 1,        # 女巫
            "hunter": 1,       # 猎人
            "villager": 3,     # 平民
        }
    ),
}


@dataclass
class GameConfig:
    """游戏配置"""
    # 默认玩家数量
    default_num_players: int = 12
    
    # 默认板型
    default_board: str = "预女猎白+狼王"
    
    # 最大游戏轮次
    max_rounds: int = 20
    
    # 其他游戏设置
    enable_replay: bool = True
    replay_save_path: str = "replays"
    
    # AI 行为配置 - 场景特定的 temperature 参数
    # 发言场景（需要创造性）
    ai_temperature_speech: float = 0.8
    
    # 夜晚行动场景（需要理性决策）
    ai_temperature_night_action: float = 0.6
    
    # 投票决策场景（需要理性分析）
    ai_temperature_voting: float = 0.6
    
    # 关键决策场景（需要最理性）
    ai_temperature_critical: float = 0.4
    
    # 一般对话场景
    ai_temperature_general: float = 0.7


class Config:
    """
    统一配置管理器
    
    配置加载优先级（从高到低）：
    1. 环境变量
    2. .env 文件
    3. 默认值
    """
    
    def __init__(self):
        """初始化配置，从环境变量和 .env 文件加载"""
        self._load_dotenv()
        self.api_keys = self._load_api_keys()
        self.model_settings = self._load_model_config()
        self.game = self._load_game_config()
        self._log_config_summary()
    
    def _load_dotenv(self):
        """加载 .env 文件（如果存在）"""
        try:
            from dotenv import load_dotenv
            env_path = self._find_env_file()
            if env_path:
                load_dotenv(env_path)
                logger.info(f"已加载配置文件: {env_path}")
        except ImportError:
            # 如果没有安装 python-dotenv，尝试手动加载
            env_path = self._find_env_file()
            if env_path:
                self._manual_load_env(env_path)
    
    def _find_env_file(self) -> Optional[str]:
        """查找 .env 文件"""
        # 从当前文件向上查找项目根目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        
        env_file = os.path.join(project_root, ".env")
        if os.path.exists(env_file):
            return env_file
        return None
    
    def _manual_load_env(self, env_path: str):
        """手动加载 .env 文件（当没有 python-dotenv 时）"""
        try:
            with open(env_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip().strip('"').strip("'")
                        if key and value:
                            os.environ[key] = value
            logger.info(f"手动加载配置文件: {env_path}")
        except Exception as e:
            logger.warning(f"加载 .env 文件失败: {e}")
    
    def _load_api_keys(self) -> APIKeysConfig:
        """加载 API Keys 配置"""
        config = APIKeysConfig()
        
        # 加载千问 API Keys
        config.qianwen_keys = self._load_keys_from_env("QIANWEN")
        
        # 加载 DeepSeek API Keys
        config.deepseek_keys = self._load_keys_from_env("DEEPSEEK")
        config.deepseek_reasoner_keys = self._load_keys_from_env("DEEPSEEK_REASONER")
        if not config.deepseek_reasoner_keys:
            # 如果没有单独的 reasoner keys，使用 deepseek 的 keys
            config.deepseek_reasoner_keys = config.deepseek_keys
        
        # 加载 OpenAI API Keys (未来支持)
        config.openai_keys = self._load_keys_from_env("OPENAI")
        
        # 加载 Claude API Keys (未来支持)
        config.claude_keys = self._load_keys_from_env("CLAUDE")
        
        return config
    
    def _load_keys_from_env(self, prefix: str) -> List[str]:
        """
        从环境变量加载 API Keys（支持3种方式）
        
        优先级：
        1. {PREFIX}_API_KEYS (逗号分隔)
        2. {PREFIX}_API_KEY_0, {PREFIX}_API_KEY_1, ...
        3. {PREFIX}_API_KEY (单个)
        """
        keys = []
        
        # 方式1: 逗号分隔
        keys_str = os.getenv(f"{prefix}_API_KEYS", "")
        if keys_str:
            keys = [key.strip() for key in keys_str.split(",") if key.strip()]
            if keys:
                logger.debug(f"从 {prefix}_API_KEYS 加载了 {len(keys)} 个 API key")
                return keys
        
        # 方式2: 多个环境变量
        index = 0
        while True:
            key = os.getenv(f"{prefix}_API_KEY_{index}", None)
            if key:
                keys.append(key.strip())
                index += 1
            else:
                break
        if keys:
            logger.debug(f"从 {prefix}_API_KEY_{{0..{len(keys)-1}}} 加载了 {len(keys)} 个 API key")
            return keys
        
        # 方式3: 单个环境变量（支持逗号分隔的多个key）
        single_key = os.getenv(f"{prefix}_API_KEY", None)
        if single_key:
            # 检查是否包含逗号（多个key）
            if "," in single_key:
                keys = [key.strip() for key in single_key.split(",") if key.strip()]
                logger.debug(f"从 {prefix}_API_KEY 加载了 {len(keys)} 个 API key（逗号分隔）")
            else:
                keys = [single_key.strip()]
                logger.debug(f"从 {prefix}_API_KEY 加载了 1 个 API key")
        
        return keys
    
    def _load_model_config(self) -> ModelSettings:
        """加载模型配置"""
        config = ModelSettings()
        
        # 千问配置
        config.qianwen_model = os.getenv("QIANWEN_MODEL", config.qianwen_model)
        config.qianwen_base_url = os.getenv("QIANWEN_BASE_URL", config.qianwen_base_url)
        config.qianwen_temperature = float(os.getenv("QIANWEN_TEMPERATURE", str(config.qianwen_temperature)))
        config.qianwen_max_tokens = int(os.getenv("QIANWEN_MAX_TOKENS", str(config.qianwen_max_tokens)))
        
        # DeepSeek Chat 配置
        config.deepseek_chat_model = os.getenv("DEEPSEEK_CHAT_MODEL", config.deepseek_chat_model)
        config.deepseek_chat_base_url = os.getenv("DEEPSEEK_CHAT_BASE_URL", config.deepseek_chat_base_url)
        config.deepseek_chat_temperature = float(os.getenv("DEEPSEEK_TEMPERATURE", str(config.deepseek_chat_temperature)))
        config.deepseek_chat_max_tokens = int(os.getenv("DEEPSEEK_MAX_TOKENS", str(config.deepseek_chat_max_tokens)))
        
        # DeepSeek Reasoner 配置（temperature 固定为 1.0）
        config.deepseek_reasoner_model = os.getenv("DEEPSEEK_REASONER_MODEL", config.deepseek_reasoner_model)
        config.deepseek_reasoner_base_url = os.getenv("DEEPSEEK_REASONER_BASE_URL", config.deepseek_reasoner_base_url)
        config.deepseek_reasoner_max_tokens = int(os.getenv("DEEPSEEK_REASONER_MAX_TOKENS", str(config.deepseek_reasoner_max_tokens)))
        
        return config
    
    def _load_game_config(self) -> GameConfig:
        """加载游戏配置"""
        config = GameConfig()
        
        config.default_num_players = int(os.getenv("GAME_NUM_PLAYERS", str(config.default_num_players)))
        config.default_board = os.getenv("GAME_DEFAULT_BOARD", config.default_board)
        config.max_rounds = int(os.getenv("GAME_MAX_ROUNDS", str(config.max_rounds)))
        config.enable_replay = os.getenv("GAME_ENABLE_REPLAY", "true").lower() == "true"
        config.replay_save_path = os.getenv("GAME_REPLAY_SAVE_PATH", config.replay_save_path)
        
        # AI 行为配置 - 场景特定的 temperature
        config.ai_temperature_speech = float(os.getenv("AI_TEMPERATURE_SPEECH", str(config.ai_temperature_speech)))
        config.ai_temperature_night_action = float(os.getenv("AI_TEMPERATURE_NIGHT_ACTION", str(config.ai_temperature_night_action)))
        config.ai_temperature_voting = float(os.getenv("AI_TEMPERATURE_VOTING", str(config.ai_temperature_voting)))
        config.ai_temperature_critical = float(os.getenv("AI_TEMPERATURE_CRITICAL", str(config.ai_temperature_critical)))
        config.ai_temperature_general = float(os.getenv("AI_TEMPERATURE_GENERAL", str(config.ai_temperature_general)))
        
        return config
    
    def _log_config_summary(self):
        """记录配置摘要"""
        logger.info("=" * 60)
        logger.info("配置加载完成")
        logger.info("=" * 60)
        logger.info(f"API Keys:")
        logger.info(f"  千问: {len(self.api_keys.qianwen_keys)} 个")
        logger.info(f"  DeepSeek: {len(self.api_keys.deepseek_keys)} 个")
        logger.info(f"  DeepSeek Reasoner: {len(self.api_keys.deepseek_reasoner_keys)} 个")
        logger.info(f"游戏配置:")
        logger.info(f"  默认玩家数: {self.game.default_num_players}")
        logger.info(f"  默认板型: {self.game.default_board}")
        logger.info(f"  模型分配策略: 轮询分配 (round_robin)")
        logger.info(f"  最大轮次: {self.game.max_rounds}")
        logger.info(f"  回放保存: {'启用' if self.game.enable_replay else '禁用'}")
        logger.info(f"  回放路径: {self.game.replay_save_path}")
        logger.info(f"AI行为配置:")
        logger.info(f"  发言场景 temperature: {self.game.ai_temperature_speech}")
        logger.info(f"  夜晚行动 temperature: {self.game.ai_temperature_night_action}")
        logger.info(f"  投票决策 temperature: {self.game.ai_temperature_voting}")
        logger.info(f"  关键决策 temperature: {self.game.ai_temperature_critical}")
        logger.info(f"  一般对话 temperature: {self.game.ai_temperature_general}")
        logger.info(f"  Prompt框架: v2.0深度思维框架（已整合）")
        logger.info("=" * 60)


# 全局配置实例
_global_config: Optional[Config] = None


def get_config() -> Config:
    """获取全局配置实例（单例）"""
    global _global_config
    if _global_config is None:
        _global_config = Config()
    return _global_config


def reset_config():
    """重置全局配置（用于测试）"""
    global _global_config
    _global_config = None

