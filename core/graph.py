"""
聊天Graph定义
使用追踪功能增强的Graph创建函数
"""
from typing import Dict, Any
from langgraph.graph import StateGraph, END
from core.state import ChatState
from core.nodes import ChatNodes
from core.graph_tracker import GraphTracker, create_tracked_chat_graph
from config.settings import ENABLE_GRAPH_LOGGING


def create_chat_graph():
    """创建聊天状态图"""
    if ENABLE_GRAPH_LOGGING:
        # 使用带追踪的Graph
        tracker = create_tracked_chat_graph()
        return tracker
    else:
        # 使用原始Graph（向后兼容）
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