#!/usr/bin/env python3
"""
二次开发示例：自定义聊天助手

这个示例展示了如何在现有项目基础上进行二次开发，
添加自定义意图类型和处理逻辑。
"""

import asyncio
import os
from typing import Dict, Any

# 设置环境变量（在实际项目中可以在父项目配置）
os.environ["OPENAI_API_KEY"] = "your_openai_api_key_here"

# 导入聊天助手核心模块
from core.state import ChatState
from core.nodes import ChatNodes
from core.graph import create_chat_graph


class CustomChatNodes(ChatNodes):
    """自定义聊天节点，扩展原有功能"""

    @staticmethod
    async def custom_intent_classifier(state: ChatState) -> ChatState:
        """自定义意图分类器，添加新意图类型"""
        user_input = state["user_input"].lower()

        # 添加自定义意图识别逻辑
        custom_keywords = ["天气", "温度", "预报", "weather", "temperature"]

        if any(keyword in user_input for keyword in custom_keywords):
            state["intent"] = "weather_query"
            state["intent_confidence"] = 0.8
            return state

        # 如果没有匹配自定义意图，调用原有的意图分类器
        return await ChatNodes.intent_classifier(state)

    @staticmethod
    async def weather_processing(state: ChatState) -> ChatState:
        """天气查询处理节点"""
        if state["intent"] != "weather_query":
            return state

        # 模拟天气查询逻辑
        # 在实际项目中可以调用天气API
        user_input = state["user_input"]

        if "北京" in user_input:
            weather_info = "北京今天晴天，温度15-25°C"
        elif "上海" in user_input:
            weather_info = "上海今天多云，温度18-28°C"
        else:
            weather_info = "今天天气晴朗，温度适宜"

        state["response"] = f"天气查询结果：{weather_info}"
        state["response_type"] = "weather"

        return state


def create_custom_chat_graph():
    """创建自定义聊天状态图"""
    # 获取基础图
    graph = create_chat_graph()

    # 添加自定义节点
    graph.add_node("custom_intent_classifier", CustomChatNodes.custom_intent_classifier)
    graph.add_node("weather_processing", CustomChatNodes.weather_processing)

    # 修改图的边以包含自定义节点
    # 在意图分类后添加天气处理
    graph.add_edge("intent_classifier", "weather_processing")

    # 从天气处理节点连接到相应的结束节点
    graph.add_conditional_edges(
        "weather_processing",
        lambda state: END if state["intent"] == "weather_query" else "route_based_on_intent",
        {
            END: END,
            "route_based_on_intent": "route_based_on_intent"
        }
    )

    return graph


async def test_custom_assistant():
    """测试自定义聊天助手"""
    print("🤖 自定义聊天助手测试")
    print("=" * 50)

    # 测试用例
    test_cases = [
        "今天北京天气怎么样？",
        "请帮我写一个Python函数",
        "上海的温度是多少？",
        "你好，请介绍一下你自己"
    ]

    # 创建自定义图
    graph = create_custom_chat_graph()

    for i, user_input in enumerate(test_cases, 1):
        print(f"\n测试 {i}: {user_input}")
        print("-" * 30)

        # 创建初始状态
        state: ChatState = {
            "user_input": user_input,
            "messages": [{"role": "user", "content": user_input}],
            "intent": "",
            "intent_confidence": 0.0,
            "image_data": [],
            "image_analysis": None,
            "code_query": None,
            "mcp_results": None,
            "code_match_score": None,
            "generated_code": None,
            "response": "",
            "response_type": "text",
            "stream_tokens": []
        }

        try:
            # 执行聊天流程
            result = await graph.ainvoke(state)

            print(f"识别意图: {result['intent']}")
            print(f"置信度: {result['intent_confidence']:.2f}")
            print(f"响应类型: {result['response_type']}")
            print(f"响应内容: {result['response']}")

        except Exception as e:
            print(f"处理失败: {e}")


class CustomAPIIntegration:
    """API集成示例类"""

    def __init__(self):
        self.graph = create_custom_chat_graph()

    async def process_message(self, message: str, images: list = None) -> Dict[str, Any]:
        """处理用户消息"""
        state: ChatState = {
            "user_input": message,
            "messages": [{"role": "user", "content": message}],
            "intent": "",
            "intent_confidence": 0.0,
            "image_data": images or [],
            "image_analysis": None,
            "code_query": None,
            "mcp_results": None,
            "code_match_score": None,
            "generated_code": None,
            "response": "",
            "response_type": "text",
            "stream_tokens": []
        }

        result = await self.graph.ainvoke(state)

        # 返回标准化的响应格式
        return {
            "content": result["response"],
            "intent": result["intent"],
            "confidence": result["intent_confidence"],
            "response_type": result["response_type"],
            "metadata": {
                "processing_path": "custom_graph",
                "has_images": bool(images)
            }
        }


async def demo_api_integration():
    """演示API集成"""
    print("\n" + "=" * 50)
    print("🌐 API集成演示")
    print("=" * 50)

    api = CustomAPIIntegration()

    # 模拟API调用
    test_messages = [
        "查询天气",
        "生成排序算法",
        "今天上海的温度"
    ]

    for message in test_messages:
        print(f"\n请求: {message}")

        result = await api.process_message(message)

        print(f"响应: {result['content']}")
        print(f"意图: {result['intent']} (置信度: {result['confidence']:.2f})")
        print(f"元数据: {result['metadata']}")


if __name__ == "__main__":
    """主函数"""
    # 检查OpenAI API密钥
    if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your_openai_api_key_here":
        print("⚠️  请设置有效的OPENAI_API_KEY环境变量")
        print("在运行前请编辑此文件，设置您的API密钥")
        exit(1)

    # 运行测试
    asyncio.run(test_custom_assistant())

    # 运行API集成演示
    asyncio.run(demo_api_integration())

    print("\n" + "=" * 50)
    print("✅ 自定义聊天助手示例运行完成")
    print("=" * 50)