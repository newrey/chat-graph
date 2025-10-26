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

```bash
pip install -r requirements.txt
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

- `OPENAI_API_KEY`: OpenAI API 密钥（必需）
- `OPENAI_BASE_URL`: OpenAI API 基础 URL
- `MULTIMODAL_MODEL`: 多模态模型名称
- `CODE_MODEL`: 代码生成模型名称
- `CHAT_MODEL`: 通用对话模型名称
- `MCP_SERVER_HOST`: MCP 服务器地址
- `MCP_SERVER_PORT`: MCP 服务器端口
- `APP_HOST`: 应用绑定地址
- `APP_PORT`: 应用端口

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

## 故障排除

### 常见问题

1. **API 密钥错误**: 检查 `.env` 文件中的 `OPENAI_API_KEY` 配置
2. **MCP 服务器连接失败**: 确保 MCP 服务器正在运行且端口正确
3. **图片处理失败**: 检查图片格式和大小是否符合要求

### 日志查看

应用启动时会显示详细的日志信息，可以帮助诊断问题。

## 许可证

MIT License
