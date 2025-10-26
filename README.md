# LangGraph 聊天助手

基于 LangGraph 构建的智能聊天助手，支持图片识别、代码生成和通用对话功能。

## 功能特性

- **意图识别**: 自动识别用户输入意图（图片识别、代码生成、通用对话）
- **图片识别**: 调用多模态大模型分析图片内容
- **代码生成**: 集成 MCP 工具搜索代码库，智能生成代码
- **流式传输**: 支持 OpenAI 兼容的流式 API 接口
- **模块化设计**: 使用 LangGraph 状态机管理对话流程

## 项目结构

```
chat-assistant/
├── main.py                 # 主应用入口
├── requirements.txt        # 依赖管理
├── config/
│   └── settings.py        # 配置管理
├── core/
│   ├── graph.py           # LangGraph 状态图定义
│   ├── nodes.py           # 各个处理节点
│   └── state.py           # 状态管理
├── services/
│   ├── mcp_client.py      # MCP 客户端
│   ├── openai_client.py   # OpenAI 客户端
│   └── image_processor.py # 图片处理
├── api/
│   └── routes.py          # API 路由
└── utils/
    └── helpers.py         # 工具函数
```

## 快速开始

### 1. 安装依赖

项目提供三个依赖版本，适应不同场景：

#### 最小化版本（推荐）
仅包含核心功能，减少依赖冲突：
```bash
pip install -r requirements_minimal.txt
```

#### 标准版本
包含图片处理功能：
```bash
pip install -r requirements_standard.txt
```

#### 完整版本
包含所有功能（代码搜索、图片处理等）：
```bash
pip install -r requirements_full.txt
```

#### 默认版本
默认使用最小化版本：
```bash
pip install -r requirements.txt  # 等同于 requirements_minimal.txt
```

### 2. 配置环境变量

复制环境变量模板并配置您的 OpenAI API 密钥：

```bash
cp .env.example .env
```

编辑 `.env` 文件，设置您的 OpenAI API 密钥：

```env
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. 启动 MCP 服务器（可选）

如果需要代码搜索功能，启动 MCP 服务器：

```bash
python mcp_server.py
```

### 4. 启动聊天助手

```bash
python main.py
```

服务将在 `http://localhost:8000` 启动。

## API 使用

### 基础聊天接口

```bash
curl -X POST "http://localhost:8000/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "你好，请帮我分析这张图片", "images": ["base64_image_data"]}
    ]
  }'
```

### 流式聊天接口

```bash
curl -X POST "http://localhost:8000/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "请帮我写一个Python函数计算斐波那契数列"}
    ],
    "stream" : true
  }'
```

### 健康检查

```bash
curl "http://localhost:8000/health"
```

## 功能说明

### 图片识别

当用户输入包含图片或明确要求分析图片时，系统会：
1. 自动识别图片识别意图
2. 调用 GPT-4V 等多模态模型
3. 返回详细的图片分析结果

### 代码生成

当用户要求生成代码时，系统会：
1. 使用 MCP 工具搜索相关代码库
2. 计算查询与代码片段的匹配度
3. 根据匹配度决定是否使用搜索结果
4. 调用代码模型生成高质量代码

### 通用对话

对于其他类型的请求，系统会：
1. 使用通用对话模型处理
2. 提供流畅的自然语言交互体验

## 配置选项

在 `.env` 文件中可以配置以下选项：

### 核心配置
- `OPENAI_API_KEY`: OpenAI API 密钥（必需）
- `OPENAI_BASE_URL`: OpenAI API 基础 URL

### 模型配置
- `MULTIMODAL_MODEL`: 多模态模型名称（默认: gpt-4-vision-preview）
- `CODE_MODEL`: 代码生成模型名称（默认: gpt-4）
- `CHAT_MODEL`: 通用对话模型名称（默认: gpt-3.5-turbo）

### 意图分类器配置
- `INTENT_MODEL`: 意图分类专用模型（可选，默认使用 CHAT_MODEL）
- `INTENT_SYSTEM_PROMPT`: 意图分类系统提示词（可选）
- `DEFAULT_INTENT`: 默认意图类型（默认: general_chat）
- `DEFAULT_CONFIDENCE`: 默认置信度阈值（默认: 0.5）
- `CODE_MATCH_THRESHOLD`: 代码匹配阈值（默认: 0.3）

### 服务器配置
- `MCP_SERVER_HOST`: MCP 服务器地址（默认: localhost）
- `MCP_SERVER_PORT`: MCP 服务器端口（默认: 8001）
- `APP_HOST`: 应用绑定地址（默认: 0.0.0.0）
- `APP_PORT`: 应用端口（默认: 8000）
- `DEBUG`: 调试模式（默认: false）

## 开发说明

### 添加新的意图类型

1. 在 `core/state.py` 中添加新的意图类型
2. 在 `core/nodes.py` 中实现对应的处理节点
3. 更新意图分类器的系统提示词
4. 在路由函数中添加新的处理逻辑

### 扩展 MCP 工具

1. 在 `mcp_server.py` 中添加新的工具类
2. 在 `services/mcp_client.py` 中添加对应的客户端方法
3. 在代码生成节点中集成新的工具功能

## 依赖精简方案

项目采用模块化设计，支持按需安装依赖：

### 依赖版本说明

- **最小化版本 (`requirements_minimal.txt`)**: 仅包含核心功能（4个包）
  - `langgraph`: AI编排框架
  - `openai`: OpenAI API客户端
  - `fastapi`: Web框架
  - `uvicorn`: ASGI服务器
  - `pydantic`: 数据验证

- **标准版本 (`requirements_standard.txt`)**: 包含图片处理功能（6个包）
  - 包含最小化版本的所有依赖
  - `python-multipart`: 文件上传支持
  - `pillow`: 图片处理

- **完整版本 (`requirements_full.txt`)**: 包含所有功能（9个包）
  - 包含标准版本的所有依赖
  - `langchain-core`: MCP工具支持
  - `langchain-openai`: OpenAI集成
  - `httpx`: HTTP客户端
  - `aiofiles`: 异步文件操作
  - `python-dotenv`: 环境变量管理
  - `pytest`: 测试框架
  - `pytest-asyncio`: 异步测试支持

### 优雅降级机制

- **MCP客户端**: 在没有 `httpx` 等依赖时会优雅降级，返回友好的错误信息而不是崩溃
- **配置管理**: 使用标准 `os.getenv` 替代 `pydantic-settings`，减少依赖冲突
- **模块化导入**: 所有组件支持可选导入，即使缺少依赖也能正常运行核心功能

### 故障排除

### 常见问题

1. **API 密钥错误**: 检查 `.env` 文件中的 `OPENAI_API_KEY` 配置
2. **MCP 服务器连接失败**: 确保 MCP 服务器正在运行且端口正确
3. **图片处理失败**: 检查图片格式和大小是否符合要求
4. **依赖冲突**: 使用最小化版本减少依赖冲突

### 日志查看

应用启动时会显示详细的日志信息，可以帮助诊断问题。

## 二次开发

本项目设计为高度可扩展的架构，便于在其他项目中进行二次开发。

### 主要扩展点

1. **自定义意图类型** - 添加新的意图识别和处理逻辑
2. **自定义处理节点** - 扩展现有的状态机工作流
3. **集成外部服务** - 连接其他API和服务
4. **自定义配置** - 调整模型选择、参数设置等

详细二次开发指南请参考：[DEVELOPMENT_GUIDE.md](./DEVELOPMENT_GUIDE.md)

示例代码请参考：[examples/custom_assistant_example.py](./examples/custom_assistant_example.py)

## 许可证

MIT License
