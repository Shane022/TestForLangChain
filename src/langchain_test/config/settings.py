"""
配置管理模块

提供环境变量加载、API密钥管理和配置验证功能。
"""

import os
from typing import Dict, Optional
from dotenv import load_dotenv


class Config:
    """配置类，管理项目配置参数"""
    
    def __init__(
        self,
        anthropic_api_key: str,
        anthropic_base_url: Optional[str] = None,
        default_model: str = "claude-3-5-sonnet-20241022",
        default_temperature: float = 0.7,
        default_max_tokens: int = 1024,
        debug: bool = False,
        log_level: str = "INFO"
    ):
        self.ANTHROPIC_API_KEY = anthropic_api_key
        self.ANTHROPIC_BASE_URL = anthropic_base_url
        self.DEFAULT_MODEL = default_model
        self.DEFAULT_TEMPERATURE = default_temperature
        self.DEFAULT_MAX_TOKENS = default_max_tokens
        self.DEBUG = debug
        self.LOG_LEVEL = log_level
    
    @classmethod
    def load_from_env(cls, env_file: Optional[str] = None) -> 'Config':
        """
        从环境变量加载配置
        
        Args:
            env_file: .env 文件路径（可选）
            
        Returns:
            Config: 配置对象
            
        Raises:
            ValueError: 缺少必需的环境变量时抛出
        """
        # 加载 .env 文件
        if env_file:
            load_dotenv(env_file)
        else:
            load_dotenv()
        
        # 获取 API 密钥
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError(
                "未找到 ANTHROPIC_API_KEY 环境变量。"
                "请在 .env 文件中设置或通过环境变量提供。"
            )
        
        # 获取可选配置
        base_url = os.getenv("ANTHROPIC_BASE_URL")
        default_model = os.getenv("DEFAULT_MODEL", "claude-3-5-sonnet-20241022")
        default_temperature = float(os.getenv("DEFAULT_TEMPERATURE", "0.7"))
        default_max_tokens = int(os.getenv("DEFAULT_MAX_TOKENS", "1024"))
        debug = os.getenv("DEBUG", "False").lower() == "true"
        log_level = os.getenv("LOG_LEVEL", "INFO")
        
        return cls(
            anthropic_api_key=api_key,
            anthropic_base_url=base_url,
            default_model=default_model,
            default_temperature=default_temperature,
            default_max_tokens=default_max_tokens,
            debug=debug,
            log_level=log_level
        )
    
    def validate(self) -> bool:
        """
        验证配置的有效性
        
        Returns:
            bool: 配置是否有效
        """
        # 检查 API 密钥是否存在
        if not self.ANTHROPIC_API_KEY:
            return False
        
        # 检查温度范围
        if not (0 <= self.DEFAULT_TEMPERATURE <= 2):
            return False
        
        # 检查最大令牌数
        if self.DEFAULT_MAX_TOKENS <= 0:
            return False
        
        return True
    
    def __repr__(self) -> str:
        """返回配置的字符串表示（隐藏敏感信息）"""
        masked_key = f"{self.ANTHROPIC_API_KEY[:7]}...{self.ANTHROPIC_API_KEY[-4:]}" if self.ANTHROPIC_API_KEY else "None"
        return (
            f"Config(api_key={masked_key}, "
            f"model={self.DEFAULT_MODEL}, "
            f"temperature={self.DEFAULT_TEMPERATURE}, "
            f"max_tokens={self.DEFAULT_MAX_TOKENS})"
        )


def load_config(env_file: Optional[str] = None) -> Dict[str, any]:
    """
    加载配置并返回字典
    
    Args:
        env_file: .env 文件路径（可选）
        
    Returns:
        Dict: 配置字典
    """
    config = Config.load_from_env(env_file)
    return {
        "api_key": config.ANTHROPIC_API_KEY,
        "base_url": config.ANTHROPIC_BASE_URL,
        "model": config.DEFAULT_MODEL,
        "temperature": config.DEFAULT_TEMPERATURE,
        "max_tokens": config.DEFAULT_MAX_TOKENS,
        "debug": config.DEBUG,
        "log_level": config.LOG_LEVEL
    }


def get_api_key() -> str:
    """
    获取 Anthropic API 密钥
    
    Returns:
        str: API 密钥
        
    Raises:
        ValueError: 未找到或无效的 API 密钥时抛出
    """
    load_dotenv()
    api_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not api_key:
        raise ValueError(
            "未找到 ANTHROPIC_API_KEY 环境变量。"
            "请在 .env 文件中设置或通过环境变量提供。"
        )
    
    return api_key
