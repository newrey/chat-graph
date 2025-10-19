from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import json
import asyncio

from core.state import ChatState, Message
from core.nodes import create_chat_graph
from services.image_processor import image_processor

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

@app.post("/v1/chat/completions", response_model=ChatResponse)
async def chat_completion(request: ChatRequest):
    """OpenAI兼容的聊天接口"""
    try:
        # 获取最后一条用户消息
        user_messages = [msg for msg in request.messages if msg.role == "user"]
        if not user_messages:
            raise HTTPException(status_code=400, detail="需要用户消息")
        
        last_user_message = user_messages[-1]
        
        # 构建初始状态
        initial_state: ChatState = {
            "user_input": last_user_message.content,
            "messages": [msg.dict() for msg in request.messages],
            "intent": "",
            "intent_confidence": 0.0,
            "image_data": last_user_message.images,
            "image_analysis": None,
            "code_query": None,
            "mcp_results": None,
            "code_match_score": None,
            "generated_code": None,
            "response": "",
            "response_type": "text",
            "stream_tokens": []
        }
        
        # 执行聊天图
        final_state = await chat_graph.ainvoke(initial_state)
        
        # 构建响应
        metadata = {}
        if final_state["response_type"] == "image_analysis":
            metadata["image_analysis"] = final_state["image_analysis"]
        elif final_state["response_type"] == "code":
            metadata.update({
                "generated_code": final_state["generated_code"],
                "mcp_match_score": final_state["code_match_score"],
                "mcp_results_count": len(final_state["mcp_results"] or [])
            })
        
        return ChatResponse(
            response=final_state["response"],
            response_type=final_state["response_type"],
            intent=final_state["intent"],
            intent_confidence=final_state["intent_confidence"],
            metadata=metadata
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理请求时出错: {str(e)}")

@app.post("/v1/chat/completions/stream")
async def chat_completion_stream(request: ChatRequest):
    """流式聊天接口"""
    async def generate():
        try:
            # 获取最后一条用户消息
            user_messages = [msg for msg in request.messages if msg.role == "user"]
            if not user_messages:
                yield f"data: {json.dumps({'error': '需要用户消息'})}\n\n"
                return
            
            last_user_message = user_messages[-1]
            
            # 构建初始状态
            initial_state: ChatState = {
                "user_input": last_user_message.content,
                "messages": [msg.dict() for msg in request.messages],
                "intent": "",
                "intent_confidence": 0.0,
                "image_data": last_user_message.images,
                "image_analysis": None,
                "code_query": None,
                "mcp_results": None,
                "code_match_score": None,
                "generated_code": None,
                "response": "",
                "response_type": "text",
                "stream_tokens": []
            }
            
            # 执行聊天图
            final_state = await chat_graph.ainvoke(initial_state)
            
            # 流式返回结果
            for token in final_state["stream_tokens"]:
                yield f"data: {json.dumps({'token': token})}\n\n"
                await asyncio.sleep(0.01)  # 模拟流式输出
            
            # 发送结束信号
            yield f"data: {json.dumps({'done': True})}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )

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
            "stream_chat": "/v1/chat/completions/stream", 
            "health": "/health"
        }
    }
