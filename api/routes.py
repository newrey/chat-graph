from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import json
import asyncio
import time

from core.state import ChatState, Message
from core.graph import create_chat_graph
from core.graph_tracker import GraphTracker
from services.image_processor import image_processor
from utils.logger import get_logger, generate_request_id

# 获取日志器
request_logger = get_logger()

app = FastAPI(title="LangGraph Chat Assistant", version="1.0.0")

# 全局聊天图实例
chat_graph = create_chat_graph()

class ChatRequest(BaseModel):
    """聊天请求模型"""
    messages: List[Message]
    stream: bool = False

class ChatResponse(BaseModel):
    """聊天响应模型"""
    response: str
    response_type: str
    intent: str
    intent_confidence: float
    metadata: Optional[Dict[str, Any]] = None

class OpenAIChoice(BaseModel):
    """OpenAI选择项模型"""
    index: int
    message: Optional[Dict[str, str]] = None
    delta: Optional[Dict[str, str]] = None
    finish_reason: Optional[str] = None

class OpenAIUsage(BaseModel):
    """OpenAI使用情况模型"""
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

class OpenAIResponse(BaseModel):
    """OpenAI兼容响应模型"""
    id: str
    object: str
    created: int
    choices: List[OpenAIChoice]
    usage: Optional[OpenAIUsage] = None
    metadata: Optional[Dict[str, Any]] = None

@app.post("/v1/chat/completions")
async def chat_completion(request: ChatRequest):
    """OpenAI兼容的聊天接口，支持流式输出"""

    # 生成请求ID
    request_id = generate_request_id()

    # 记录请求开始
    request_logger.info(request_id, "收到聊天请求", {
        "stream": request.stream,
        "message_count": len(request.messages),
        "has_images": any(msg.images for msg in request.messages)
    })

    if request.stream:
        # 流式响应处理
        async def generate_stream_response():
            """生成流式响应"""
            import time
            import uuid

            try:
                # 获取最后一条用户消息
                user_messages = [msg for msg in request.messages if msg.role == "user"]
                if not user_messages:
                    error_data = {
                        "error": {
                            "message": "需要用户消息",
                            "type": "invalid_request_error"
                        }
                    }
                    request_logger.error(request_id, "流式请求缺少用户消息", {
                        "error": "no_user_messages"
                    })
                    yield f"data: {json.dumps(error_data)}\n\n"
                    yield "data: [DONE]\n\n"
                    return

                last_user_message = user_messages[-1]

                # 处理多模态内容：提取文本和图片
                user_input = ""
                image_data = last_user_message.images or []

                if isinstance(last_user_message.content, str):
                    # 如果是字符串内容，直接使用
                    user_input = last_user_message.content
                elif isinstance(last_user_message.content, list):
                    # 如果是内容数组，提取文本和图片
                    for item in last_user_message.content:
                        if isinstance(item, dict) and item.get('type') == 'text':
                            user_input += item.get('text', '')
                        elif isinstance(item, dict) and item.get('type') == 'image_url':
                            # 从data URL中提取base64数据
                            image_url = item.get('image_url', {}).get('url', '')
                            if image_url.startswith('data:image/'):
                                # 提取base64部分
                                base64_data = image_url.split(',', 1)[-1]
                                image_data.append(base64_data)

                # 构建初始状态
                initial_state: ChatState = {
                    "user_input": user_input,
                    "messages": [msg.model_dump() for msg in request.messages],
                    "intent": "",
                    "intent_confidence": 0.0,
                    "image_data": image_data if image_data else None,
                    "image_analysis": None,
                    "code_query": None,
                    "mcp_results": None,
                    "code_match_score": None,
                    "generated_code": None,
                    "response": "",
                    "response_type": "text",
                    "stream_tokens": [],
                    "request_id": request_id  # 添加请求ID到状态中
                }

                # 记录请求详情
                request_logger.debug(request_id, "流式请求详情", {
                    "user_input": user_input[:100],
                    "image_count": len(image_data),
                    "stream_mode": True
                })

                # 执行聊天图
                start_time = time.time()
                final_state = await chat_graph.ainvoke(initial_state)
                execution_time = time.time() - start_time

                # 生成响应 ID 和时间戳
                response_id = f"chatcmpl-{uuid.uuid4().hex[:24]}"
                created_time = int(time.time())

                # 记录Graph执行结果
                request_logger.info(request_id, "Graph执行完成，开始流式响应", {
                    "execution_time": execution_time,
                    "response_length": len(final_state["response"]),
                    "intent": final_state.get("intent", "unknown"),
                    "intent_confidence": final_state.get("intent_confidence", 0.0),
                    "response_type": final_state.get("response_type", "unknown")
                })

                # 发送流式响应
                response_text = final_state["response"]

                # 将响应拆分为字符块进行流式输出
                for i, char in enumerate(response_text):
                    chunk_data = {
                        "id": response_id,
                        "object": "chat.completion.chunk",
                        "created": created_time,
                        "choices": [
                            {
                                "index": 0,
                                "delta": {"content": char},
                                "finish_reason": None
                            }
                        ]
                    }
                    yield f"data: {json.dumps(chunk_data, ensure_ascii=False)}\n\n"
                    await asyncio.sleep(0.01)

                # 发送结束消息（包含metadata）
                done_data = {
                    "id": response_id,
                    "object": "chat.completion.chunk",
                    "created": created_time,
                    "choices": [
                        {
                            "index": 0,
                            "delta": {},
                            "finish_reason": "stop"
                        }
                    ],
                    "metadata": {
                        "intent": final_state.get("intent", "general_chat"),
                        "intent_confidence": final_state.get("intent_confidence", 0.0),
                        "response_type": final_state.get("response_type", "text"),
                        "processing_path": final_state.get("intent", "general_chat"),
                        "timestamp": created_time,
                        "has_image_data": bool(final_state.get("image_data")),
                        "has_mcp_results": bool(final_state.get("mcp_results")),
                        "code_match_score": final_state.get("code_match_score"),
                        "request_id": request_id
                    }
                }
                yield f"data: {json.dumps(done_data, ensure_ascii=False)}\n\n"
                yield "data: [DONE]\n\n"

                # 记录流式响应完成
                request_logger.info(request_id, "流式响应完成", {
                    "response_id": response_id,
                    "total_chars": len(response_text),
                    "stream_chunks": len(response_text)
                })

            except Exception as e:
                import traceback
                error_data = {
                    "error": {
                        "message": str(e),
                        "type": "internal_server_error"
                    }
                }
                request_logger.exception(request_id, "流式请求处理异常", e, {
                    "error_type": "stream_exception",
                    "stack_trace": traceback.format_exc()
                })
                yield f"data: {json.dumps(error_data)}\n\n"
                yield "data: [DONE]\n\n"

        return StreamingResponse(
            generate_stream_response(),
            media_type="text/plain",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            }
        )
    else:
        # 非流式响应处理
        try:
            # 获取最后一条用户消息
            user_messages = [msg for msg in request.messages if msg.role == "user"]
            if not user_messages:
                request_logger.error(request_id, "非流式请求缺少用户消息", {
                    "error": "no_user_messages"
                })
                raise HTTPException(status_code=400, detail="需要用户消息")

            last_user_message = user_messages[-1]

            # 处理多模态内容：提取文本和图片
            user_input = ""
            image_data = last_user_message.images or []

            if isinstance(last_user_message.content, str):
                # 如果是字符串内容，直接使用
                user_input = last_user_message.content
            elif isinstance(last_user_message.content, list):
                # 如果是内容数组，提取文本和图片
                for item in last_user_message.content:
                    if isinstance(item, dict) and item.get('type') == 'text':
                        user_input += item.get('text', '')
                    elif isinstance(item, dict) and item.get('type') == 'image_url':
                        # 从data URL中提取base64数据
                        image_url = item.get('image_url', {}).get('url', '')
                        if image_url.startswith('data:image/'):
                            # 提取base64部分
                            base64_data = image_url.split(',', 1)[-1]
                            image_data.append(base64_data)

            # 构建初始状态
            initial_state: ChatState = {
                "user_input": user_input,
                "messages": [msg.model_dump() for msg in request.messages],
                "intent": "",
                "intent_confidence": 0.0,
                "image_data": image_data if image_data else None,
                "image_analysis": None,
                "code_query": None,
                "mcp_results": None,
                "code_match_score": None,
                "generated_code": None,
                "response": "",
                "response_type": "text",
                "stream_tokens": [],
                "request_id": request_id  # 添加请求ID到状态中
            }

            # 记录请求详情
            request_logger.debug(request_id, "非流式请求详情", {
                "user_input": user_input[:100],
                "image_count": len(image_data),
                "stream_mode": False
            })

            # 执行聊天图
            start_time = time.time()
            final_state = await chat_graph.ainvoke(initial_state)
            execution_time = time.time() - start_time

            # 记录Graph执行结果
            request_logger.info(request_id, "Graph执行完成", {
                "execution_time": execution_time,
                "response_length": len(final_state["response"]),
                "intent": final_state.get("intent", "unknown"),
                "intent_confidence": final_state.get("intent_confidence", 0.0),
                "response_type": final_state.get("response_type", "unknown")
            })

            # 生成响应 ID 和时间戳
            import uuid
            response_id = f"chatcmpl-{uuid.uuid4().hex[:24]}"
            created_time = int(time.time())

            # 计算令牌使用情况（简化版本）
            prompt_tokens = sum(len(msg.content or '') for msg in request.messages) // 4
            completion_tokens = len(final_state["response"]) // 4

            # 构建 OpenAI 兼容的响应
            response_data = {
                "id": response_id,
                "object": "chat.completion",
                "created": created_time,
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": final_state["response"]
                        },
                        "finish_reason": "stop"
                    }
                ],
                "usage": {
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "total_tokens": prompt_tokens + completion_tokens
                },
                "metadata": {
                    "intent": final_state.get("intent", "general_chat"),
                    "intent_confidence": final_state.get("intent_confidence", 0.0),
                    "response_type": final_state.get("response_type", "text"),
                    "processing_path": final_state.get("intent", "general_chat"),
                    "timestamp": created_time,
                    "has_image_data": bool(final_state.get("image_data")),
                    "has_mcp_results": bool(final_state.get("mcp_results")),
                    "code_match_score": final_state.get("code_match_score"),
                    "request_id": request_id
                }
            }

            request_logger.info(request_id, "非流式响应完成", {
                "response_id": response_id,
                "total_tokens": prompt_tokens + completion_tokens,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens
            })

            return response_data

        except Exception as e:
            import traceback
            request_logger.exception(request_id, "非流式请求处理异常", e, {
                "error_type": "non_stream_exception",
                "stack_trace": traceback.format_exc()
            })
            raise HTTPException(status_code=500, detail=f"处理请求时出错: {str(e)}")

@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {"status": "healthy", "service": "LangGraph Chat Assistant"}

@app.get("/")
async def root():
    """根端点"""
    return {
        "message": "LangGraph Chat Assistant API",
        "version": "1.0.0",
        "endpoints": {
            "chat": "/v1/chat/completions",
            "health": "/health"
        },
        "note": "使用 /v1/chat/completions 接口，通过 stream 字段控制是否流式输出"
    }