"""
日志配置模块
提供统一的日志配置
"""
import logging
import os
from datetime import datetime


def _get_project_root():
    """获取项目根目录"""
    current_file = os.path.abspath(__file__)
    # panda_common/logger_config.py -> panda_common -> project_root
    return os.path.dirname(os.path.dirname(current_file))


def _load_log_config():
    """从环境变量加载日志配置"""
    # 加载 .env 文件（如果存在）
    try:
        from dotenv import load_dotenv
        project_root = _get_project_root()
        env_file = os.path.join(project_root, ".env")
        if os.path.exists(env_file):
            load_dotenv(env_file)
    except ImportError:
        # 如果没有安装 python-dotenv，尝试手动加载
        project_root = _get_project_root()
        env_file = os.path.join(project_root, ".env")
        if os.path.exists(env_file):
            try:
                with open(env_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#') and '=' in line:
                            key, value = line.split('=', 1)
                            key = key.strip()
                            value = value.strip().strip('"').strip("'")
                            if key and value:
                                os.environ[key] = value
            except Exception:
                pass
    
    # 读取配置
    log_level_str = os.getenv("LOG_LEVEL", "INFO").upper()
    log_level_map = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL,
    }
    log_level = log_level_map.get(log_level_str, logging.INFO)
    
    log_dir = os.getenv("LOG_DIR", "logs")
    console_enabled = os.getenv("LOG_CONSOLE_ENABLED", "true").lower() == "true"
    file_enabled = os.getenv("LOG_FILE_ENABLED", "true").lower() == "true"
    
    return log_level, log_dir, console_enabled, file_enabled


def setup_logger(name: str = "panda_werewolf", level: int = None):
    """
    设置日志器
    
    Args:
        name: 日志器名称
        level: 日志级别（如果为None，则从环境变量读取）
    
    Returns:
        配置好的logger对象
    """
    logger = logging.getLogger(name)
    
    # 如果已经配置过，直接返回
    if logger.handlers:
        return logger
    
    # 从环境变量加载日志配置
    log_level, log_dir, console_enabled, file_enabled = _load_log_config()
    
    # 如果指定了 level 参数，优先使用参数值
    if level is not None:
        log_level = level
    
    logger.setLevel(log_level)
    
    # 创建日志目录（相对于项目根目录）
    project_root = _get_project_root()
    if not os.path.isabs(log_dir):
        log_dir = os.path.join(project_root, log_dir)
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # 日期格式
    date_str = datetime.now().strftime("%Y%m%d")
    
    # 控制台处理器
    if console_enabled:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)
        console_format = logging.Formatter(
            '%(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_format)
        logger.addHandler(console_handler)
    
    # 文件处理器（INFO级别）
    if file_enabled:
        info_log_file = os.path.join(log_dir, f"panda_info_{date_str}.log")
        info_handler = logging.FileHandler(info_log_file, encoding='utf-8')
        info_handler.setLevel(logging.INFO)
        file_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        info_handler.setFormatter(file_format)
        logger.addHandler(info_handler)
        
        # 文件处理器（ERROR级别）
        error_log_file = os.path.join(log_dir, f"panda_error_{date_str}.log")
        error_handler = logging.FileHandler(error_log_file, encoding='utf-8')
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(file_format)
        logger.addHandler(error_handler)
    
    return logger


# 全局logger实例
logger = setup_logger()

