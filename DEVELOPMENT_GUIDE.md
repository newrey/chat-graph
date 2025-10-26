# 二次开发指南

本指南介绍如何在其他项目中基于该LangGraph聊天助手进行二次开发。

## 项目架构概览

```
chat-assistant/
├── config/
│   └── settings.py          # 配置管理（使用标准os.getenv）
├── core/
│   ├── graph.py             # LangGraph状态图定义
│   ├── nodes.py             # 处理节点：意图分类、图片识别、代码生成、通用对话
│   └── state.py             # 状态定义（TypedDict）
├── services/
│   ├── openai_client.py     # OpenAI客户端（核心）
│   ├── mcp_client.py        # MCP客户端（可选依赖）
│   └── image_processor.py   # 图片处理器（可选依赖）
├── api/
│   └── routes.py            # FastAPI路由
└── utils/
    └── helpers.py           # 工具函数
```

## 集成方式

### 1. 作为独立服务集成

将整个项目作为微服务集成到现有系统中：

```python
# 在您的项目中调用聊天助手API
import httpx

async def chat_with_assistant(user_input: str, images: list = None):
    """调用聊天助手服务"""
    messages = [{"role": "user", "content": user_input}]
    if images:
        messages[0]["images"] = images

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/v1/chat/completions",
            json={
                "messages": messages,
                "stream": False
            }
        )

        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"]
        else:
            raise Exception(f"API调用失败: {response.text}")
```

### 2. 作为库集成到现有代码

直接导入核心模块到您的项目中：

```python
import sys
sys.path.append("/path/to/chat-assistant")

from core.nodes import create_chat_graph
from core.state import ChatState

async def process_user_query(user_input: str):
    """直接使用聊天助手的状态机"""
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

    # 执行LangGraph工作流
    graph = create_chat_graph()
    result = await graph.ainvoke(state)

    return result["response"]
```

### 3. 扩展自定义节点

添加新的处理节点到现有状态机：

```python
from core.nodes import ChatNodes
from core.state import ChatState
from typing import Dict, Any

class CustomNodes(ChatNodes):
    """自定义处理节点"""

    @staticmethod
    async def custom_processing_node(state: ChatState) -> ChatState:
        """自定义处理逻辑"""
        user_input = state["user_input"]

        # 您的自定义处理逻辑
        if "自定义关键词" in user_input:
            state["intent"] = "custom_intent"
            state["intent_confidence"] = 0.9

        return state

# 在现有图中添加自定义节点
def create_extended_chat_graph():
    from core.graph import create_chat_graph

    # 获取基础图
    graph = create_chat_graph()

    # 添加自定义节点
    graph.add_node("custom_processing", CustomNodes.custom_processing_node)

    # 修改边以包含自定义节点
    # ...

    return graph
```

## 配置自定义

### 环境变量配置

项目使用标准的环境变量管理，可以在父项目中统一管理：

```python
import os

# 在您的项目中设置环境变量
os.environ["OPENAI_API_KEY"] = "your_api_key"
os.environ["CHAT_MODEL"] = "gpt-4"  # 自定义模型
os.environ["INTENT_SYSTEM_PROMPT"] = "您的自定义意图分类提示词"

# 然后导入并使用聊天助手
from core.nodes import create_chat_graph
```

### 自定义模型配置

```python
# config/custom_settings.py
import os
from config.settings import *

# 覆盖默认配置
CHAT_MODEL = os.getenv("CHAT_MODEL", "your-custom-model")
CODE_MODEL = os.getenv("CODE_MODEL", "your-code-model")

# 自定义意图分类器配置
INTENT_MODEL = os.getenv("INTENT_MODEL", CHAT_MODEL)
INTENT_SYSTEM_PROMPT = os.getenv("INTENT_SYSTEM_PROMPT", """
您的自定义意图分类提示词...
""")
```

## 功能扩展

### 添加新的意图类型

1. 在状态定义中添加新意图：

```python
# core/state.py
from typing import Literal

IntentType = Literal[
    "image_recognition",
    "code_generation",
    "general_chat",
    "custom_intent"  # 新增意图
]
```

2. 实现新的处理节点：

```python
# custom_nodes.py
from core.state import ChatState

class CustomIntentNode:
    @staticmethod
    async def process_custom_intent(state: ChatState) -> ChatState:
        """处理自定义意图"""
        if state["intent"] == "custom_intent":
            # 您的处理逻辑
            state["response"] = "这是自定义意图的处理结果"
            state["response_type"] = "custom"

        return state
```

3. 更新意图分类器：

```python
# 在意图分类器提示词中添加新意图的描述
INTENT_SYSTEM_PROMPT = """
你是一个意图分类器。请分析用户输入，判断其意图类型：

可能的意图：
1. image_recognition - 用户提供了图片或要求分析图片
2. code_generation - 用户要求生成代码、修改代码或解决编程问题
3. custom_intent - 用户询问关于[您的业务领域]的问题
4. general_chat - 其他对话、帮助请求或一般性问题

请返回JSON格式：{"intent": "意图类型", "confidence": 置信度(0-1), "reason": "判断理由"}
"""
```

### 集成外部服务

```python
# services/custom_service.py
class CustomService:
    def __init__(self):
        self.api_key = os.getenv("CUSTOM_SERVICE_API_KEY")

    async def process_data(self, data: str) -> str:
        """调用外部服务处理数据"""
        # 您的服务调用逻辑
        return "处理结果"

custom_service = CustomService()

# 在节点中使用
async def custom_processing_with_service(state: ChatState) -> ChatState:
    if state["intent"] == "custom_intent":
        result = await custom_service.process_data(state["user_input"])
        state["response"] = result

    return state
```

## 部署优化

### 最小化部署

对于资源受限的环境，使用最小依赖版本：

```bash
# 仅安装核心功能
pip install -r requirements_minimal.txt

# 启动服务
python main.py
```

### 容器化部署

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# 复制最小化依赖
COPY requirements_minimal.txt .
RUN pip install -r requirements_minimal.txt

# 复制应用代码
COPY . .

# 设置环境变量
ENV OPENAI_API_KEY=your_api_key
ENV APP_HOST=0.0.0.0
ENV APP_PORT=8000

EXPOSE 8000

CMD ["python", "main.py"]
```

### 配置管理

在Kubernetes或Docker Compose中管理配置：

```yaml
# docker-compose.yml
version: '3.8'
services:
  chat-assistant:
    build: .
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - OPENAI_BASE_URL=${OPENAI_BASE_URL}
      - CHAT_MODEL=gpt-3.5-turbo
      - DEBUG=false
```

## 测试与调试

### 单元测试

```python
# test_custom_nodes.py
import pytest
from core.state import ChatState
from custom_nodes import CustomIntentNode

@pytest.mark.asyncio
async def test_custom_intent_processing():
    """测试自定义意图处理"""
    state: ChatState = {
        "user_input": "自定义问题",
        "intent": "custom_intent",
        # ... 其他状态字段
    }

    result = await CustomIntentNode.process_custom_intent(state)

    assert result["response"] == "这是自定义意图的处理结果"
    assert result["response_type"] == "custom"
```

### 集成测试

```python
# test_integration.py
import pytest
from core.graph import create_chat_graph

@pytest.mark.asyncio
async def test_extended_graph():
    """测试扩展后的图"""
    graph = create_extended_chat_graph()

    state = {
        "user_input": "自定义问题",
        "messages": [{"role": "user", "content": "自定义问题"}],
        "intent": "",
        # ... 其他初始状态
    }

    result = await graph.ainvoke(state)

    assert "response" in result
    assert result["intent"] in ["custom_intent", "general_chat"]
```

## 最佳实践

### 1. 错误处理

```python
from typing import Optional

def safe_import(module_name: str) -> Optional[object]:
    """安全导入，避免依赖缺失导致的崩溃"""
    try:
        module = __import__(module_name)
        return module
    except ImportError:
        return None

# 使用示例
mcp_client = safe_import("services.mcp_client")
if mcp_client:
    # 使用MCP功能
    pass
else:
    # 优雅降级
    print("MCP功能不可用，跳过代码搜索")
```

### 2. 配置管理

```python
# 使用环境变量提供默认值
import os

class Config:
    @property
    def openai_api_key(self) -> str:
        return os.getenv("OPENAI_API_KEY", "")

    @property
    def custom_setting(self) -> str:
        return os.getenv("CUSTOM_SETTING", "default_value")

config = Config()
```

### 3. 日志记录

```python
import logging

logger = logging.getLogger(__name__)

async def custom_processing(state: ChatState) -> ChatState:
    try:
        # 处理逻辑
        logger.info(f"处理自定义意图: {state['intent']}")
        return state
    except Exception as e:
        logger.error(f"自定义处理失败: {e}")
        state["response"] = "处理失败，请稍后重试"
        return state
```

## 故障排除

### 常见问题

1. **依赖冲突**: 使用最小化版本减少冲突
2. **配置错误**: 确保所有必需的环境变量已设置
3. **模型调用失败**: 检查OpenAI API密钥和网络连接
4. **意图分类不准确**: 调整意图分类器的提示词

### 调试技巧

```python
# 启用调试模式
import os
os.environ["DEBUG"] = "true"

# 查看状态流转
async def debug_graph_execution():
    graph = create_chat_graph()

    # 设置调试回调
    async def debug_callback(state):
        print(f"当前状态: {state}")
        return state

    # 在节点间添加调试钩子
    # ...
```