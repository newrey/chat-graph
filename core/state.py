from typing import TypedDict, List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field

class TextContent(BaseModel):
    """文本内容"""
    type: str = "text"
    text: str

class ImageURL(BaseModel):
    """图片URL"""
    url: str

class ImageContent(BaseModel):
    """图片内容"""
    type: str = "image_url"
    image_url: ImageURL

ContentItem = Union[TextContent, ImageContent]

class Message(BaseModel):
    """消息模型 - 支持OpenAI多模态格式"""
    role: str  # user, assistant, system
    content: Union[str, List[ContentItem]] = Field(..., description="消息内容，可以是字符串或包含文本/图像的内容数组")
    images: Optional[List[str]] = None  # 向后兼容的base64编码图片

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
