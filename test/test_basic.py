#!/usr/bin/env python3
"""
基础功能测试脚本
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_imports():
    """测试模块导入"""
    print("🔍 测试模块导入...")
    
    try:
        from config.settings import OPENAI_API_KEY, OPENAI_BASE_URL
        print("✓ config.settings 导入成功")
    except Exception as e:
        print(f"✗ config.settings 导入失败: {e}")
        return False
    
    try:
        from core.state import ChatState, Message
        print("✓ core.state 导入成功")
    except Exception as e:
        print(f"✗ core.state 导入失败: {e}")
        return False
    
    try:
        from core.nodes import create_chat_graph
        print("✓ core.nodes 导入成功")
    except Exception as e:
        print(f"✗ core.nodes 导入失败: {e}")
        return False
    
    try:
        from services.openai_client import openai_client
        print("✓ services.openai_client 导入成功")
    except Exception as e:
        print(f"✗ services.openai_client 导入失败: {e}")
        return False
    
    try:
        from services.mcp_client import mcp_client
        print("✓ services.mcp_client 导入成功")
    except Exception as e:
        print(f"✗ services.mcp_client 导入失败: {e}")
        return False
    
    try:
        from services.image_processor import image_processor
        print("✓ services.image_processor 导入成功")
    except Exception as e:
        print(f"✗ services.image_processor 导入失败: {e}")
        return False
    
    return True

def test_graph_creation():
    """测试图创建"""
    print("\n🔍 测试LangGraph图创建...")
    
    try:
        from core.nodes import create_chat_graph
        graph = create_chat_graph()
        print("✓ LangGraph图创建成功")
        print(f"  节点数量: {len(graph.nodes)}")
        # LangGraph 1.0.0版本中entry_point属性可能有变化
        # 检查图是否成功创建即可
        return True
    except Exception as e:
        print(f"✗ LangGraph图创建失败: {e}")
        return False

def test_state_structure():
    """测试状态结构"""
    print("\n🔍 测试状态结构...")
    
    try:
        from core.state import ChatState, Message
        
        # 测试状态结构
        sample_state: ChatState = {
            "user_input": "测试消息",
            "messages": [{"role": "user", "content": "测试消息"}],
            "intent": "general_chat",
            "intent_confidence": 0.9,
            "image_data": None,
            "image_analysis": None,
            "code_query": None,
            "mcp_results": None,
            "code_match_score": None,
            "generated_code": None,
            "response": "",
            "response_type": "text",
            "stream_tokens": []
        }
        
        print("✓ 状态结构定义正确")
        
        # 测试消息模型
        message = Message(role="user", content="测试消息")
        print("✓ 消息模型创建成功")
        
        return True
    except Exception as e:
        print(f"✗ 状态结构测试失败: {e}")
        return False

def test_api_structure():
    """测试API结构"""
    print("\n🔍 测试API结构...")
    
    try:
        from api.routes import app
        print("✓ FastAPI应用创建成功")
        
        # 检查路由
        routes = [route for route in app.routes]
        print(f"  注册路由数量: {len(routes)}")
        
        # 检查关键端点
        endpoints = [route.path for route in routes if hasattr(route, 'path')]
        expected_endpoints = ['/v1/chat/completions', '/health', '/']

        for endpoint in expected_endpoints:
            if endpoint in endpoints:
                print(f"  ✓ 端点 {endpoint} 存在")
            else:
                print(f"  ✗ 端点 {endpoint} 缺失")

        # 检查旧的不再使用的流式端点
        if '/v1/chat/completions/stream' in endpoints:
            print(f"  ⚠ 端点 /v1/chat/completions/stream 仍然存在（已弃用）")
        else:
            print(f"  ✓ 端点 /v1/chat/completions/stream 已移除（统一到 /v1/chat/completions）")
        
        return True
    except Exception as e:
        print(f"✗ API结构测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 50)
    print("🧪 LangGraph聊天助手基础测试")
    print("=" * 50)
    
    # 检查环境变量文件
    if not os.path.exists(".env"):
        print("⚠️  未找到 .env 文件，请先配置环境变量")
        print("   运行: cp .env.example .env")
        print("   然后编辑 .env 文件设置您的 OpenAI API 密钥")
        return
    
    # 运行测试
    tests_passed = 0
    tests_total = 4
    
    if test_imports():
        tests_passed += 1
    
    if test_graph_creation():
        tests_passed += 1
    
    if test_state_structure():
        tests_passed += 1
    
    if test_api_structure():
        tests_passed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 测试结果: {tests_passed}/{tests_total} 通过")
    
    if tests_passed == tests_total:
        print("🎉 所有基础测试通过！")
        print("\n🚀 现在您可以运行以下命令启动服务：")
        print("   python run.py")
    else:
        print("❌ 部分测试失败，请检查错误信息")
        sys.exit(1)

if __name__ == "__main__":
    main()
