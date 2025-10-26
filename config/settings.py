from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """应用配置设置"""

    # OpenAI配置
    openai_api_key: str
    openai_base_url: Optional[str] = "https://api.openai.com/v1"

    # 模型配置
    multimodal_model: str = "gpt-4-vision-preview"
    code_model: str = "gpt-4"
    chat_model: str = "gpt-3.5-turbo"

    # 意图分类器配置
    intent_model: Optional[str] = None  # 意图分类专用模型，如不设置则使用CHAT_MODEL
    intent_system_prompt: Optional[str] = None  # 意图分类系统提示词
    default_intent: str = "general_chat"  # 默认意图类型
    default_confidence: float = 0.5  # 默认置信度
    code_match_threshold: float = 0.3  # 代码匹配阈值

    # MCP服务器配置
    mcp_server_host: str = "localhost"
    mcp_server_port: int = 8001

    # 应用配置
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    debug: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# 全局配置实例
settings = Settings()
