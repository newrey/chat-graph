# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a LangGraph-based intelligent chat assistant that supports image recognition, code generation, and general conversation functionality. The system uses a state machine architecture to route requests to appropriate processing modules based on detected intent.

## Architecture

### Core Components

- **State Management** (`core/state.py`): Defines `ChatState` TypedDict that tracks conversation state including user input, intent classification, image data, MCP search results, and generated responses
- **Graph Orchestration** (`core/graph.py`): LangGraph state machine that routes requests through intent classification → specialized processing → response generation
- **Processing Nodes** (`core/nodes.py`): Individual nodes for intent classification, image processing, code generation, and general chat
- **Service Layer** (`services/`): Client wrappers for OpenAI API, MCP server, and image processing
- **API Layer** (`api/routes.py`): FastAPI endpoints providing **fully OpenAI-compatible** chat completions API with unified endpoint

### Key Design Patterns

- **State Machine Architecture**: Uses LangGraph to manage conversation flow with typed state transitions
- **Intent-Based Routing**: Automatically classifies user input into one of three categories: image recognition, code generation, or general chat
- **MCP Integration**: Supports code search and file reading through Model Context Protocol (MCP) tools
- **OpenAI API Compatibility**: Unified `/v1/chat/completions` endpoint with `stream` parameter for both streaming and non-streaming responses
- **Standards Compliance**: Returns responses in OpenAI-compatible format for seamless integration with existing clients

## Development Commands

### Running the Application

```bash
# Start with interactive setup (recommended for development)
python run.py

# Start directly
python main.py

# Start MCP server only
python mcp_server.py
```

### Testing

```bash
# Run basic functionality tests
python test/test_basic.py

# Run logging tests
python test/test_logging.py

# Run model compatibility tests
python test/test_model_compatibility.py

# Run tests with verbose output
python -m pytest test/test_basic.py -v
```

### Environment Setup

```bash
# 使用uv安装依赖（推荐）
uv sync

# 或者使用传统pip方式
pip install -r requirements.txt

# 复制环境模板并配置API密钥
cp .env.example .env
# 编辑.env文件设置OPENAI_API_KEY和其他配置
```

### 使用uv进行依赖管理

```bash
# 安装所有依赖（包括开发依赖）
uv sync --all-extras

# 仅安装生产依赖
uv sync

# 添加新依赖
uv add package_name

# 添加开发依赖
uv add --dev package_name

# 更新依赖
uv sync --upgrade

# 生成requirements.txt（向后兼容）
uv pip compile -o requirements.txt
```

## Configuration

Key environment variables in `.env`:
- `OPENAI_API_KEY`: Required OpenAI API key
- `OPENAI_BASE_URL`: OpenAI API endpoint (default: https://api.openai.com/v1)
- Model selection: `MULTIMODAL_MODEL`, `CODE_MODEL`, `CHAT_MODEL`
- MCP server: `MCP_SERVER_HOST`, `MCP_SERVER_PORT`
- Application: `APP_HOST`, `APP_PORT`, `DEBUG`

## API Endpoints

- `POST /v1/chat/completions` - **Unified chat completion endpoint** (supports both streaming and non-streaming)
  - Set `"stream": true` in request body for streaming responses
  - Set `"stream": false` (default) for standard JSON responses
  - **OpenAI API compatible** - works with any OpenAI-compatible client
- `GET /health` - Health check
- `GET /` - API information

### API Usage Examples

**Standard (non-streaming) request:**
```bash
curl -X POST "http://localhost:8000/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "Hello!"}
    ],
    "stream": false
  }'
```

**Streaming request:**
```bash
curl -X POST "http://localhost:8000/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "Hello!"}
    ],
    "stream": true
  }'
```

**Request Format:**
```json
{
  "messages": [
    {"role": "user", "content": "Your message here"}
  ],
  "stream": true
}
```

**Response Format (non-streaming):**
```json
{
  "id": "chatcmpl-123",
  "object": "chat.completion",
  "created": 1677652288,
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Response content"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 9,
    "completion_tokens": 12,
    "total_tokens": 21
  }
}
```

## Adding New Intent Types

1. Add intent type to `ChatState.intent` enum in `core/state.py`
2. Implement processing logic in `core/nodes.py`
3. Update intent classification system prompt
4. Add route handlers in `api/routes.py`

## MCP Tool Extension

1. Add tool classes to `mcp_server.py`
2. Implement client methods in `services/mcp_client.py`
3. Integrate with code generation nodes

## Key Files

- `main.py`: Application entry point
- `run.py`: Interactive startup script with dependency checks
- `core/graph.py`: Main LangGraph state machine definition
- `core/nodes.py`: Individual processing nodes
- `api/routes.py`: FastAPI route handlers
- `config/settings.py`: Pydantic settings management

## 其它事项
始终用中文回答