import os
from typing import Optional
import sys

def load_env_file():
    """
    无依赖的.env文件加载函数
    手动解析.env文件并设置环境变量
    """
    env_file = ".env"
    if not os.path.exists(env_file):
        return

    try:
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # 跳过空行和注释
                if not line or line.startswith('#'):
                    continue
                # 解析键值对
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()

                    # 去除行尾注释
                    if '#' in value:
                        value = value.split('#')[0].strip()

                    # 如果有引号，去除引号
                    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
                        value = value[1:-1]

                    # 如果环境变量尚未设置，则设置它
                    if key and os.getenv(key) is None:
                        os.environ[key] = value
                        print(f"[config] 从.env加载: {key}={value[:20]}..." if len(value) > 20 else f"[config] 从.env加载: {key}={value}")
    except Exception as e:
        print(f"[config] 加载.env文件失败: {e}")

# 在导入其他模块之前加载.env文件
load_env_file()

def get_env_bool(key: str, default: bool = False) -> bool:
    """从环境变量获取布尔值"""
    value = os.getenv(key, "").lower()
    return value in ("true", "1", "yes", "on")

def get_env_int(key: str, default: int) -> int:
    """从环境变量获取整数值"""
    try:
        return int(os.getenv(key, str(default)))
    except (ValueError, TypeError):
        return default

def get_env_float(key: str, default: float) -> float:
    """从环境变量获取浮点数值"""
    try:
        return float(os.getenv(key, str(default)))
    except (ValueError, TypeError):
        return default

# 配置常量
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")

# 模型配置
MULTIMODAL_MODEL = os.getenv("MULTIMODAL_MODEL", "gpt-4-vision-preview")
CODE_MODEL = os.getenv("CODE_MODEL", "gpt-4")
CHAT_MODEL = os.getenv("CHAT_MODEL", "gpt-3.5-turbo")

# 意图分类器配置
INTENT_MODEL = os.getenv("INTENT_MODEL")  # 意图分类专用模型，如不设置则使用CHAT_MODEL
INTENT_SYSTEM_PROMPT = os.getenv("INTENT_SYSTEM_PROMPT")  # 意图分类系统提示词
DEFAULT_INTENT = os.getenv("DEFAULT_INTENT", "general_chat")
DEFAULT_CONFIDENCE = get_env_float("DEFAULT_CONFIDENCE", 0.5)
CODE_MATCH_THRESHOLD = get_env_float("CODE_MATCH_THRESHOLD", 0.3)

# MCP服务器配置
MCP_SERVER_HOST = os.getenv("MCP_SERVER_HOST", "localhost")
MCP_SERVER_PORT = get_env_int("MCP_SERVER_PORT", 8001)

# 应用配置
APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
APP_PORT = get_env_int("APP_PORT", 8000)
DEBUG = get_env_bool("DEBUG", False)

# 日志配置
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = os.getenv("LOG_FORMAT", "json")  # json 或 text
ENABLE_REQUEST_LOGGING = get_env_bool("ENABLE_REQUEST_LOGGING", True)
ENABLE_GRAPH_LOGGING = get_env_bool("ENABLE_GRAPH_LOGGING", True)
