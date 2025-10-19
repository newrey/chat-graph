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
