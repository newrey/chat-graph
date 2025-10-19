import httpx
from typing import List, Dict, Any
from config.settings import settings

class MCPClient:
    """MCP客户端"""
    
    def __init__(self):
        self.base_url = f"http://{settings.mcp_server_host}:{settings.mcp_server_port}"
    
    async def search_code(self, query: str, language: str = "all") -> Dict[str, Any]:
        """搜索代码"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/tools/search_code",
                    json={"query": query, "language": language},
                    timeout=30.0
                )
                return response.json()
        except Exception as e:
            return {
                "results": [],
                "total_count": 0,
                "query": query,
                "language": language,
                "error": str(e)
            }
    
    async def read_file(self, file_path: str) -> Dict[str, Any]:
        """读取文件"""
        try:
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
