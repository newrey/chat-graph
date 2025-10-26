import asyncio
from typing import Any, List, Dict
from mcp.server import Server
from mcp import Tool
from mcp.server.stdio import stdio_server
import json
import os

# 创建服务器实例
server = Server("code-search-server")

@server.call_tool()
async def search_code(query: str, language: str = "all") -> str:
    """搜索代码库中的相关代码片段"""

    # 模拟代码搜索功能
    # 在实际应用中，这里可以集成GitHub API、本地代码库搜索等
    sample_code_snippets = {
        "python": [
            {
                "file": "example.py",
                "code": "def hello_world():\n    print('Hello, World!')",
                "description": "简单的Python函数示例"
            },
            {
                "file": "utils.py",
                "code": "def calculate_sum(a, b):\n    return a + b",
                "description": "计算两个数的和"
            }
        ],
        "javascript": [
            {
                "file": "app.js",
                "code": "function greet(name) {\n    return `Hello, ${name}!`;\n}",
                "description": "JavaScript问候函数"
            }
        ]
    }

    # 根据查询和语言过滤结果
    results = []
    if language == "all":
        for lang_snippets in sample_code_snippets.values():
            results.extend(lang_snippets)
    else:
        results = sample_code_snippets.get(language, [])

    # 简单的关键词匹配（在实际应用中应该使用更复杂的搜索算法）
    filtered_results = [
        snippet for snippet in results
        if query.lower() in snippet["description"].lower() or
           query.lower() in snippet["code"].lower()
    ]

    return json.dumps({
        "results": filtered_results,
        "total_count": len(filtered_results),
        "query": query,
        "language": language
    }, ensure_ascii=False)

@server.call_tool()
async def read_file(file_path: str) -> str:
    """读取指定文件的内容"""

    try:
        # 在实际应用中，这里应该实现安全的文件读取逻辑
        # 这里使用示例内容
        if file_path.endswith(".py"):
            content = "# 示例Python文件内容\nprint('Hello from MCP server')"
        elif file_path.endswith(".js"):
            content = "// 示例JavaScript文件内容\nconsole.log('Hello from MCP server');"
        else:
            content = f"示例文件内容: {file_path}"

        return json.dumps({
            "file_path": file_path,
            "content": content,
            "success": True
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            "file_path": file_path,
            "error": str(e),
            "success": False
        }, ensure_ascii=False)

@server.list_tools()
async def list_tools():
    """返回可用的工具列表"""
    return [
        Tool(
            name="search_code",
            description="搜索代码库中的相关代码片段",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索查询关键词"
                    },
                    "language": {
                        "type": "string",
                        "description": "编程语言过滤",
                        "enum": ["python", "javascript", "typescript", "java", "go", "all"]
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="read_file",
            description="读取指定文件的内容",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "文件路径"
                    }
                },
                "required": ["file_path"]
            }
        )
    ]

async def main():
    """启动MCP服务器"""
    # 使用 stdio_server 启动服务器
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())
