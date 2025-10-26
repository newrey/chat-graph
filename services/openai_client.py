import base64
from typing import List, Optional, AsyncGenerator
from openai import AsyncOpenAI
from config.settings import settings

class OpenAIClient:
    """OpenAI客户端封装"""
    
    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url
        )
    
    async def chat_completion(
        self,
        messages: List[dict],
        model: str,
        stream: bool = False
    ):
        """聊天补全，支持流式输出"""
        try:
            response = await self.client.chat.completions.create(
                model=model,
                messages=messages,
                stream=stream,
                temperature=0.7,
                max_tokens=2000
            )

            if stream:
                async def stream_generator():
                    async for chunk in response:
                        if chunk.choices[0].delta.content:
                            yield chunk.choices[0].delta.content
                return stream_generator()
            else:
                return response.choices[0].message.content

        except Exception as e:
            if stream:
                async def error_generator():
                    yield f"OpenAI API错误: {str(e)}"
                return error_generator()
            else:
                return f"OpenAI API错误: {str(e)}"
    
    async def analyze_image(
        self, 
        image_data: str, 
        prompt: str = "请描述这张图片的内容"
    ) -> str:
        """分析图片内容"""
        try:
            response = await self.client.chat.completions.create(
                model=settings.multimodal_model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_data}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=1000
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"图片分析错误: {str(e)}"
    
    async def generate_code(
        self, 
        prompt: str, 
        context: Optional[str] = None,
        language: str = "python"
    ) -> str:
        """生成代码"""
        system_prompt = f"""你是一个专业的{language}程序员。请根据用户需求生成高质量的代码。
        
        要求：
        1. 代码要简洁、高效、可读性强
        2. 包含必要的注释
        3. 遵循最佳实践
        4. 如果提供了上下文，请基于上下文进行完善
        """
        
        user_content = prompt
        if context:
            user_content = f"上下文：\n{context}\n\n用户需求：\n{prompt}"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]
        
        try:
            response = await self.client.chat.completions.create(
                model=settings.code_model,
                messages=messages,
                temperature=0.3,  # 降低温度以获得更一致的代码
                max_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"代码生成错误: {str(e)}"
    
    async def general_chat(
        self,
        messages: List[dict],
        stream: bool = False
    ):
        """通用对话"""
        return await self.chat_completion(messages, settings.chat_model, stream)

# 全局客户端实例
openai_client = OpenAIClient()
