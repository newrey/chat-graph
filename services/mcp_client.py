import os
import time
from typing import List, Dict, Any
from config.settings import MCP_SERVER_HOST, MCP_SERVER_PORT
from utils.logger import get_logger

# 获取日志器
request_logger = get_logger()

class MCPClient:
    """MCP客户端 - 支持可选依赖"""

    def __init__(self):
        self.base_url = f"http://{MCP_SERVER_HOST}:{MCP_SERVER_PORT}"
        self._httpx_available = self._check_httpx_available()

    def _check_httpx_available(self) -> bool:
        """检查httpx是否可用"""
        try:
            import httpx
            return True
        except ImportError:
            return False

    async def search_code(self, query: str, language: str = "all", request_id: str = "unknown") -> Dict[str, Any]:
        """搜索代码 - 支持优雅降级"""
        start_time = time.time()

        request_logger.debug(request_id, "MCP代码搜索请求", {
            "service": "mcp",
            "endpoint": "search_code",
            "query": query[:100],
            "language": language,
            "base_url": self.base_url,
            "httpx_available": self._httpx_available
        })

        if not self._httpx_available:
            execution_time = time.time() - start_time
            result = {
                "results": [],
                "total_count": 0,
                "query": query,
                "language": language,
                "error": "MCP功能不可用: httpx未安装。请安装完整依赖: pip install -r requirements_full.txt",
                "mcp_disabled": True
            }
            request_logger.warning(request_id, "MCP功能不可用，优雅降级", {
                "service": "mcp",
                "endpoint": "search_code",
                "execution_time": execution_time,
                "reason": "httpx_not_available"
            })
            return result

        try:
            import httpx
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/tools/search_code",
                    json={"query": query, "language": language},
                    timeout=30.0
                )
                result = response.json()
                execution_time = time.time() - start_time

                request_logger.info(request_id, "MCP代码搜索成功", {
                    "service": "mcp",
                    "endpoint": "search_code",
                    "results_count": len(result.get("results", [])),
                    "execution_time": execution_time,
                    "status_code": response.status_code
                })

                return result
        except Exception as e:
            execution_time = time.time() - start_time
            result = {
                "results": [],
                "total_count": 0,
                "query": query,
                "language": language,
                "error": f"MCP服务连接失败: {str(e)}",
                "mcp_disabled": False
            }
            request_logger.error(request_id, "MCP代码搜索失败", {
                "service": "mcp",
                "endpoint": "search_code",
                "error": str(e),
                "execution_time": execution_time
            })
            return result

    async def read_file(self, file_path: str) -> Dict[str, Any]:
        """读取文件 - 支持优雅降级"""
        if not self._httpx_available:
            return {
                "file_path": file_path,
                "error": "MCP功能不可用: httpx未安装",
                "success": False
            }

        try:
            import httpx
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/tools/read_file",
                    json={"file_path": file_path},
                    timeout=30.0
                )
                return response.json()
        except Exception as e:
            return {
                "file_path": file_path,
                "error": str(e),
                "success": False
            }

    def calculate_match_score(self, query: str, code_snippets: List[Dict]) -> float:
        """计算查询与代码片段的匹配度"""
        if not code_snippets:
            return 0.0

        # 简单的匹配度计算
        # 在实际应用中可以使用更复杂的算法
        total_score = 0.0
        for snippet in code_snippets:
            code_text = snippet.get("code", "").lower()
            description = snippet.get("description", "").lower()
            query_lower = query.lower()

            # 计算关键词匹配
            code_score = sum(1 for word in query_lower.split() if word in code_text) / len(query_lower.split())
            desc_score = sum(1 for word in query_lower.split() if word in description) / len(query_lower.split())

            # 加权平均
            snippet_score = (code_score * 0.6 + desc_score * 0.4)
            total_score += snippet_score

        return min(total_score / len(code_snippets), 1.0)

# 全局MCP客户端实例
mcp_client = MCPClient()
