"""
Graph执行追踪器
提供对LangGraph执行过程的详细追踪和监控
"""
import time
from typing import Dict, Any, Callable
from langgraph.graph import StateGraph
from core.state import ChatState
from utils.logger import get_graph_logger

graph_logger = get_graph_logger()

class GraphTracker:
    """Graph执行追踪器"""

    def __init__(self, graph: StateGraph):
        self.graph = graph
        self.execution_times = {}

    async def ainvoke_with_tracking(self, state: ChatState) -> ChatState:
        """执行Graph并追踪执行过程"""
        request_id = state.get("request_id", "unknown")

        # 记录Graph开始执行
        graph_logger.log_graph_start(request_id, state)
        start_time = time.time()

        try:
            # 执行Graph
            final_state = await self.graph.ainvoke(state)

            # 计算总执行时间
            execution_time = time.time() - start_time

            # 记录Graph执行完成
            graph_logger.log_graph_end(request_id, final_state, execution_time)

            return final_state

        except Exception as e:
            execution_time = time.time() - start_time
            graph_logger.request_logger.error(
                request_id,
                "Graph执行失败",
                {
                    "event": "graph_error",
                    "execution_time_seconds": execution_time,
                    "error": str(e)
                }
            )
            raise

    def wrap_node_with_tracking(self, node_name: str, node_function: Callable):
        """包装节点函数以添加追踪"""
        async def tracked_node(state: ChatState) -> ChatState:
            request_id = state.get("request_id", "unknown")
            start_time = time.time()

            # 记录节点开始执行
            graph_logger.log_node_start(request_id, node_name, state)

            try:
                # 执行原始节点函数
                result = await node_function(state)
                execution_time = time.time() - start_time

                # 记录节点执行完成
                graph_logger.log_node_end(
                    request_id, node_name, result, execution_time, success=True
                )

                return result

            except Exception as e:
                execution_time = time.time() - start_time
                graph_logger.log_node_end(
                    request_id, node_name, state, execution_time, success=False, error_msg=str(e)
                )
                raise

        return tracked_node

def create_tracked_chat_graph() -> GraphTracker:
    """创建带有追踪功能的聊天Graph"""
    from core.nodes import ChatNodes

    graph = StateGraph(ChatState)
    nodes = ChatNodes()
    tracker = GraphTracker(graph)

    # 添加带追踪的节点
    graph.add_node("intent_classifier", tracker.wrap_node_with_tracking("intent_classifier", nodes.intent_classifier))
    graph.add_node("image_recognition", tracker.wrap_node_with_tracking("image_recognition", nodes.image_recognition))
    graph.add_node("code_generation", tracker.wrap_node_with_tracking("code_generation", nodes.code_generation))
    graph.add_node("general_chat", tracker.wrap_node_with_tracking("general_chat", nodes.general_chat))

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

    # 编译Graph
    tracker.graph = graph.compile()
    return tracker