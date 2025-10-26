"""
测试日志功能
"""
import asyncio
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.graph import create_chat_graph
from core.state import ChatState
from utils.logger import get_logger

async def test_logging():
    """测试日志功能"""
    print("=== 测试日志功能 ===")

    # 测试日志器
    logger = get_logger()
    request_id = "test_request_123"

    # 测试不同级别的日志
    logger.debug(request_id, "测试调试日志", {"test_field": "debug_value"})
    logger.info(request_id, "测试信息日志", {"test_field": "info_value"})
    logger.warning(request_id, "测试警告日志", {"test_field": "warning_value"})
    logger.error(request_id, "测试错误日志", {"test_field": "error_value"})

    print("日志输出测试完成")

    # 测试Graph追踪
    print("\n=== 测试Graph追踪 ===")

    # 创建测试状态
    test_state: ChatState = {
        "user_input": "你好，可以写一个Python函数吗？",
        "messages": [{"role": "user", "content": "你好，可以写一个Python函数吗？"}],
        "intent": "",
        "intent_confidence": 0.0,
        "image_data": None,
        "image_analysis": None,
        "code_query": None,
        "mcp_results": None,
        "code_match_score": None,
        "generated_code": None,
        "response": "",
        "response_type": "text",
        "stream_tokens": [],
        "request_id": request_id
    }

    try:
        # 创建并执行Graph
        graph = create_chat_graph()

        # 测试追踪功能
        if hasattr(graph, 'ainvoke_with_tracking'):
            # 使用追踪版本的Graph
            print("使用追踪版本的Graph...")
            result = await graph.ainvoke_with_tracking(test_state)
        else:
            # 使用原始Graph
            print("使用原始Graph...")
            result = await graph.ainvoke(test_state)

        print(f"✅ Graph执行成功")
        print(f"意图: {result.get('intent')}")
        print(f"置信度: {result.get('intent_confidence')}")
        print(f"响应类型: {result.get('response_type')}")
        print(f"响应长度: {len(result.get('response', ''))}")

    except Exception as e:
        print(f"❌ Graph执行失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_logging())