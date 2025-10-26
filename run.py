#!/usr/bin/env python3
"""
LangGraph 聊天助手启动脚本
"""

import os
import sys
import subprocess
import asyncio
from pathlib import Path

# 在导入配置之前加载 .env 文件
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✓ 已加载 .env 文件")
except ImportError:
    print("⚠️  未安装 python-dotenv，将使用系统环境变量")

def check_dependencies():
    """检查依赖是否已安装"""
    try:
        import langgraph
        import openai
        import fastapi
        print("✓ 依赖检查通过")
        return True
    except ImportError as e:
        print(f"✗ 依赖检查失败: {e}")
        print("请运行: pip install -r requirements.txt")
        return False

def check_env_file():
    """检查环境变量文件"""
    env_file = Path(".env")
    if not env_file.exists():
        print("⚠️  未找到 .env 文件，正在从模板创建...")
        try:
            with open(".env.example", "r") as f:
                template = f.read()
            with open(".env", "w") as f:
                f.write(template)
            print("✓ 已创建 .env 文件，请配置您的 OpenAI API 密钥")
        except Exception as e:
            print(f"✗ 创建 .env 文件失败: {e}")
            return False
    else:
        print("✓ .env 文件存在")
    
    # 检查 API 密钥是否已配置
    with open(".env", "r") as f:
        content = f.read()
        if "your_openai_api_key_here" in content:
            print("⚠️  请编辑 .env 文件，设置您的 OpenAI API 密钥")
            return False
    
    return True

async def start_mcp_server():
    """启动 MCP 服务器"""
    print("🚀 启动 MCP 服务器...")
    try:
        # 在后台启动 MCP 服务器
        mcp_process = subprocess.Popen(
            [sys.executable, "mcp_server.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        await asyncio.sleep(2)  # 等待服务器启动
        print("✓ MCP 服务器已启动")
        return mcp_process
    except Exception as e:
        print(f"✗ 启动 MCP 服务器失败: {e}")
        return None

async def start_chat_assistant():
    """启动聊天助手"""
    print("🚀 启动 LangGraph 聊天助手...")
    try:
        # 启动主应用
        import uvicorn
        from config.settings import APP_HOST, APP_PORT, DEBUG

        print(f"📡 服务地址: http://{APP_HOST}:{APP_PORT}")
        print("🔄 按 Ctrl+C 停止服务")

        config = uvicorn.Config(
            "api.routes:app",
            host=APP_HOST,
            port=APP_PORT,
            reload=DEBUG,
            log_level="info"
        )
        server = uvicorn.Server(config)
        await server.serve()
    except KeyboardInterrupt:
        print("\n👋 服务已停止")
    except Exception as e:
        print(f"✗ 启动聊天助手失败: {e}")

async def main():
    """主函数"""
    print("=" * 50)
    print("🤖 LangGraph 聊天助手启动器")
    print("=" * 50)

    # 检查依赖
    if not check_dependencies():
        sys.exit(1)

    # 检查环境变量
    if not check_env_file():
        sys.exit(1)

    # 询问是否启动 MCP 服务器
    mcp_process = None
    try:
        use_mcp = input("是否启动 MCP 服务器进行代码搜索? (y/N): ").lower().strip()
        if use_mcp in ['y', 'yes']:
            mcp_process = await start_mcp_server()
            if not mcp_process:
                print("⚠️  将继续启动聊天助手，但代码搜索功能可能不可用")
    except EOFError:
        # 在非交互式环境中，默认不启动 MCP 服务器
        print("使用默认设置: 不启动 MCP 服务器")

    # 启动聊天助手
    await start_chat_assistant()

    # 清理 MCP 服务器进程
    if mcp_process:
        print("🛑 停止 MCP 服务器...")
        mcp_process.terminate()
        mcp_process.wait()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError as e:
        if "asyncio.run() cannot be called from a running event loop" in str(e):
            # 如果已经有一个事件循环在运行，直接运行主函数
            import asyncio as original_asyncio
            loop = original_asyncio.get_event_loop()
            if loop.is_running():
                # 在现有事件循环中运行
                loop.create_task(main())
            else:
                # 在新事件循环中运行
                loop.run_until_complete(main())
        else:
            raise
