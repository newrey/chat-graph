from typing import Dict, Any
from langgraph.graph import StateGraph, END
from core.state import ChatState
from services.openai_client import openai_client
from services.mcp_client import mcp_client
from services.image_processor import image_processor

class ChatNodes:
    """聊天节点定义"""
    
    @staticmethod
    async def intent_classifier(state: ChatState) -> ChatState:
        """意图分类节点"""
        user_input = state["user_input"]
        messages = state["messages"]

        # 提取图片数据
        images = image_processor.extract_images_from_messages(messages)

        # 使用OpenAI进行意图识别
        import os

        # 配置参数
        intent_model = os.getenv("INTENT_MODEL", os.getenv("CHAT_MODEL", "deepseek-v3.1"))
        default_intent = os.getenv("DEFAULT_INTENT", "general_chat")
        default_confidence = float(os.getenv("DEFAULT_CONFIDENCE", "0.5"))
        code_match_threshold = float(os.getenv("CODE_MATCH_THRESHOLD", "0.3"))

        system_prompt = os.getenv("INTENT_SYSTEM_PROMPT", """你是一个意图分类器。请分析用户输入，判断其意图类型：

        可能的意图：
        1. image_recognition - 用户提供了图片或要求分析图片
        2. code_generation - 用户要求生成代码、修改代码或解决编程问题
        3. general_chat - 其他对话、帮助请求或一般性问题

        请返回JSON格式：{"intent": "意图类型", "confidence": 置信度(0-1), "reason": "判断理由"}
        """)

        user_content = f"用户输入: {user_input}"
        if images:
            user_content += f"\n包含图片: 是 ({len(images)}张)"

        intent_messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ]

        try:
            # 直接获取响应字符串
            response = await openai_client.chat_completion(intent_messages, intent_model, stream=False)

            # 解析响应
            import json
            intent_data = json.loads(response)

            state["intent"] = intent_data["intent"]
            state["intent_confidence"] = intent_data["confidence"]

            # 设置相关数据
            if images:
                state["image_data"] = images

            if intent_data["intent"] == "code_generation":
                state["code_query"] = user_input

        except Exception as e:
            # 默认回退到通用对话
            state["intent"] = default_intent
            state["intent_confidence"] = default_confidence

        return state
    
    @staticmethod
    async def image_recognition(state: ChatState) -> ChatState:
        """图片识别节点"""
        if not state.get("image_data"):
            state["response"] = "未检测到图片数据"
            state["response_type"] = "text"
            return state
        
        try:
            # 处理第一张图片
            image_data = state["image_data"][0]
            compressed_image = image_processor.compress_image(image_data)
            
            # 分析图片
            analysis = await openai_client.analyze_image(compressed_image, state["user_input"])
            
            state["image_analysis"] = analysis
            state["response"] = analysis
            state["response_type"] = "image_analysis"
            
        except Exception as e:
            state["response"] = f"图片分析失败: {str(e)}"
            state["response_type"] = "text"
        
        return state
    
    @staticmethod
    async def code_generation(state: ChatState) -> ChatState:
        """代码生成节点"""
        query = state.get("code_query", "")

        try:
            import os
            code_match_threshold = float(os.getenv("CODE_MATCH_THRESHOLD", "0.3"))

            # 第一步：使用MCP工具搜索相关代码
            mcp_results = await mcp_client.search_code(query)
            code_snippets = mcp_results.get("results", [])

            state["mcp_results"] = code_snippets

            # 计算匹配度
            match_score = mcp_client.calculate_match_score(query, code_snippets)
            state["code_match_score"] = match_score

            # 根据匹配度决定是否使用MCP结果
            context = None
            if match_score > code_match_threshold:  # 使用配置的匹配度阈值
                context = "\n".join([
                    f"相关代码片段 {i+1}:\n{snippet['code']}\n描述: {snippet['description']}"
                    for i, snippet in enumerate(code_snippets[:3])  # 最多使用前3个片段
                ])

            # 生成代码
            generated_code = await openai_client.generate_code(query, context)

            state["generated_code"] = generated_code
            state["response"] = generated_code
            state["response_type"] = "code"

        except Exception as e:
            state["response"] = f"代码生成失败: {str(e)}"
            state["response_type"] = "text"

        return state
    
    @staticmethod
    async def general_chat(state: ChatState) -> ChatState:
        """通用对话节点"""
        try:
            # 使用通用模型进行对话
            messages = state["messages"]

            # 生成非流式响应（与意图分类节点保持一致）
            import os
            chat_model = os.getenv("CHAT_MODEL", "deepseek-v3.1")

            # 初始化流式令牌列表
            if "stream_tokens" not in state:
                state["stream_tokens"] = []

            # 获取非流式响应
            response = await openai_client.chat_completion(messages, chat_model, stream=False)

            # 将完整响应作为单个令牌存储
            state["stream_tokens"].append(response)
            state["response"] = response
            state["response_type"] = "text"

        except Exception as e:
            state["response"] = f"对话处理失败: {str(e)}"
            state["response_type"] = "text"

        return state
    
    @staticmethod
    def route_based_on_intent(state: ChatState) -> str:
        """路由节点：根据意图决定下一步"""
        intent = state.get("intent", "general_chat")
        
        if intent == "image_recognition":
            return "image_recognition"
        elif intent == "code_generation":
            return "code_generation"
        else:
            return "general_chat"

def create_chat_graph() -> StateGraph:
    """创建聊天状态图"""
    graph = StateGraph(ChatState)
    nodes = ChatNodes()
    
    # 添加节点
    graph.add_node("intent_classifier", nodes.intent_classifier)
    graph.add_node("image_recognition", nodes.image_recognition)
    graph.add_node("code_generation", nodes.code_generation)
    graph.add_node("general_chat", nodes.general_chat)
    
    # 设置入口点
    graph.set_entry_point("intent_classifier")
    
    # 添加路由
    graph.add_conditional_edges(
        "intent_classifier",
        nodes.route_based_on_intent,
        {
            "image_recognition": "image_recognition",
            "code_generation": "code_generation", 
            "general_chat": "general_chat"
        }
    )
    
    # 设置结束点
    graph.add_edge("image_recognition", END)
    graph.add_edge("code_generation", END)
    graph.add_edge("general_chat", END)
    
    return graph.compile()
