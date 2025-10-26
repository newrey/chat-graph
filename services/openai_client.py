import base64
import os
import time
from typing import List, Optional, AsyncGenerator
from openai import AsyncOpenAI, APIError
from config.settings import OPENAI_API_KEY, OPENAI_BASE_URL, MULTIMODAL_MODEL, CODE_MODEL, CHAT_MODEL
from utils.logger import get_logger

# 获取日志器
request_logger = get_logger()

class OpenAIClient:
    """OpenAI客户端封装"""

    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=OPENAI_API_KEY,
            base_url=OPENAI_BASE_URL
        )
    
    async def chat_completion(
        self,
        messages: List[dict],
        model: str,
        stream: bool = False,
        request_id: str = "unknown"
    ):
        """聊天补全，支持流式输出"""
        start_time = time.time()

        request_logger.debug(request_id, "OpenAI聊天补全请求", {
            "service": "openai",
            "endpoint": "chat_completion",
            "model": model,
            "stream": stream,
            "message_count": len(messages)
        })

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
                request_logger.info(request_id, "OpenAI流式响应开始", {
                    "service": "openai",
                    "endpoint": "chat_completion",
                    "model": model,
                    "response_type": "stream"
                })
                return stream_generator()
            else:
                response_content = response.choices[0].message.content
                execution_time = time.time() - start_time
                request_logger.info(request_id, "OpenAI聊天补全成功", {
                    "service": "openai",
                    "endpoint": "chat_completion",
                    "model": model,
                    "response_length": len(response_content),
                    "execution_time": execution_time,
                    "response_type": "complete"
                })
                return response_content

        except Exception as e:
            execution_time = time.time() - start_time
            request_logger.error(request_id, "OpenAI聊天补全失败", {
                "service": "openai",
                "endpoint": "chat_completion",
                "model": model,
                "error": str(e),
                "execution_time": execution_time
            })

            if stream:
                async def error_generator():
                    yield f"OpenAI API错误: {str(e)}"
                return error_generator()
            else:
                return f"OpenAI API错误: {str(e)}"
    
    async def analyze_image(
        self,
        image_data: str,
        prompt: str = "请描述这张图片的内容",
        request_id: str = "unknown"
    ) -> str:
        """分析图片内容，支持模型兼容性回退"""
        start_time = time.time()

        request_logger.debug(request_id, "OpenAI图片分析请求", {
            "service": "openai",
            "endpoint": "analyze_image",
            "image_data_size": len(image_data),
            "prompt": prompt[:100],
            "models_to_try": [MULTIMODAL_MODEL, CHAT_MODEL]
        })

        # 首先尝试使用配置的多模态模型
        models_to_try = [MULTIMODAL_MODEL, CHAT_MODEL]

        for model in models_to_try:
            try:
                response = await self.client.chat.completions.create(
                    model=model,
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

                response_content = response.choices[0].message.content
                execution_time = time.time() - start_time

                request_logger.info(request_id, "OpenAI图片分析成功", {
                    "service": "openai",
                    "endpoint": "analyze_image",
                    "model": model,
                    "response_length": len(response_content),
                    "execution_time": execution_time
                })

                return response_content

            except APIError as e:
                # 如果是模型不支持多模态的错误，尝试下一个模型
                error_msg = str(e).lower()
                if any(keyword in error_msg for keyword in ['model', 'unsupported', 'invalid', '514', '500']):
                    request_logger.warning(request_id, "图片分析模型不支持多模态，尝试下一个模型", {
                        "service": "openai",
                        "endpoint": "analyze_image",
                        "model": model,
                        "error": str(e)
                    })
                    continue
                else:
                    # 其他错误直接返回
                    execution_time = time.time() - start_time
                    request_logger.error(request_id, "OpenAI图片分析API错误", {
                        "service": "openai",
                        "endpoint": "analyze_image",
                        "model": model,
                        "error": str(e),
                        "execution_time": execution_time
                    })
                    return f"图片分析错误: {str(e)}"

            except Exception as e:
                execution_time = time.time() - start_time
                request_logger.error(request_id, "OpenAI图片分析失败", {
                    "service": "openai",
                    "endpoint": "analyze_image",
                    "model": model,
                    "error": str(e),
                    "execution_time": execution_time
                })
                return f"图片分析错误: {str(e)}"

        # 所有模型都失败，返回友好的错误信息
        execution_time = time.time() - start_time
        request_logger.error(request_id, "所有图片分析模型都失败", {
            "service": "openai",
            "endpoint": "analyze_image",
            "tried_models": models_to_try,
            "execution_time": execution_time
        })
        return "抱歉，当前配置的模型不支持图片分析功能。请检查模型配置或尝试使用支持多模态的模型。"
    
    async def generate_code(
        self,
        prompt: str,
        context: Optional[str] = None,
        language: str = "python",
        request_id: str = "unknown"
    ) -> str:
        """生成代码"""
        start_time = time.time()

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

        request_logger.debug(request_id, "OpenAI代码生成请求", {
            "service": "openai",
            "endpoint": "generate_code",
            "model": CODE_MODEL,
            "language": language,
            "prompt_length": len(prompt),
            "has_context": bool(context),
            "context_length": len(context) if context else 0
        })

        try:
            response = await self.client.chat.completions.create(
                model=CODE_MODEL,
                messages=messages,
                temperature=0.3,  # 降低温度以获得更一致的代码
                max_tokens=2000
            )

            response_content = response.choices[0].message.content
            execution_time = time.time() - start_time

            request_logger.info(request_id, "OpenAI代码生成成功", {
                "service": "openai",
                "endpoint": "generate_code",
                "model": CODE_MODEL,
                "language": language,
                "response_length": len(response_content),
                "execution_time": execution_time
            })

            return response_content
        except Exception as e:
            execution_time = time.time() - start_time
            request_logger.error(request_id, "OpenAI代码生成失败", {
                "service": "openai",
                "endpoint": "generate_code",
                "model": CODE_MODEL,
                "language": language,
                "error": str(e),
                "execution_time": execution_time
            })
            return f"代码生成错误: {str(e)}"
    
    async def general_chat(
        self,
        messages: List[dict],
        stream: bool = False
    ):
        """通用对话"""
        return await self.chat_completion(messages, CHAT_MODEL, stream)

# 全局客户端实例
openai_client = OpenAIClient()
