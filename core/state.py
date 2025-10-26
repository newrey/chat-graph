from typing import TypedDict, List, Optional, Dict, Any
from pydantic import BaseModel

class Message(BaseModel):
    """消息模型"""
    role: str  # user, assistant, system
    content: str
    images: Optional[List[str]] = None  # base64编码的图片

class ChatState(TypedDict):
    """聊天状态定义"""
    # 用户输入
    user_input: str
    messages: List[Message]
    
    # 意图识别结果
    intent: str  # "image_recognition", "code_generation", "general_chat"
    intent_confidence: float
    
    # 图片识别相关
    image_data: Optional[List[str]] = None
    image_analysis: Optional[str] = None
    
    # 代码生成相关
    code_query: Optional[str] = None
    mcp_results: Optional[List[Dict[str, Any]]] = None
    code_match_score: Optional[float] = None
    generated_code: Optional[str] = None
    
    # 最终响应
    response: str
    response_type: str  # "text", "code", "image_analysis"
    
    # 流式响应相关
    stream_tokens: Optional[List[str]] = None
