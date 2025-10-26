"""
统一的日志记录工具模块
提供结构化日志记录和请求追踪功能
"""
import uuid
from typing import Dict, Any, Optional
from datetime import datetime
import json

# 尝试导入loguru，如果不可用则使用标准日志
try:
    from loguru import logger
    LOGURU_AVAILABLE = True
except ImportError:
    import logging
    import sys
    LOGURU_AVAILABLE = False

from config.settings import LOG_LEVEL, LOG_FORMAT

class RequestLogger:
    """请求日志记录器，支持请求ID追踪"""

    def __init__(self, name: str = "langgraph_chat"):
        self.name = name
        if LOGURU_AVAILABLE:
            # 配置loguru日志格式
            self._setup_loguru()
        else:
            # 回退到标准日志
            self.logger = logging.getLogger(name)
            self.logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))

            if not self.logger.handlers:
                handler = logging.StreamHandler(sys.stdout)
                formatter = logging.Formatter(
                    '%(asctime)s - %(name)s - %(levelname)s - [%(request_id)s] - %(message)s'
                )
                handler.setFormatter(formatter)
                self.logger.addHandler(handler)

    def _setup_loguru(self):
        """配置loguru日志器"""
        if LOG_FORMAT == "json":
            # JSON格式日志
            logger.configure(
                handlers=[
                    {
                        "sink": sys.stdout,
                        "format": "{message}",
                        "serialize": True,
                        "level": LOG_LEVEL.upper()
                    }
                ]
            )
        else:
            # 文本格式日志
            logger.configure(
                handlers=[
                    {
                        "sink": sys.stdout,
                        "format": "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> | <yellow>[{extra[request_id]}]</yellow> | {message}",
                        "level": LOG_LEVEL.upper()
                    }
                ]
            )

    def _format_message(self, request_id: str, message: str, extra_data: Optional[Dict[str, Any]] = None) -> str:
        """格式化日志消息"""
        log_entry = {
            "message": message,
            "timestamp": datetime.now().isoformat(),
            "request_id": request_id,
            "logger": self.name,
            "level": None  # 由日志方法设置
        }

        if extra_data:
            log_entry.update(extra_data)

        return json.dumps(log_entry, ensure_ascii=False)

    def _log_with_loguru(self, level: str, request_id: str, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """使用loguru记录日志"""
        log_entry = {
            "request_id": request_id,
            "logger": self.name
        }

        if extra_data:
            log_entry.update(extra_data)

        log_func = getattr(logger, level)
        log_func(message, request_id=request_id, **extra_data) if extra_data else log_func(message, request_id=request_id)

    def _log_with_stdlib(self, level: str, request_id: str, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """使用标准日志库记录日志"""
        formatted_message = self._format_message(request_id, message, extra_data)
        log_func = getattr(self.logger, level)
        log_func(formatted_message, extra={'request_id': request_id})

    def info(self, request_id: str, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """记录信息级别日志"""
        if LOGURU_AVAILABLE:
            self._log_with_loguru("info", request_id, message, extra_data)
        else:
            self._log_with_stdlib("info", request_id, message, extra_data)

    def debug(self, request_id: str, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """记录调试级别日志"""
        if LOGURU_AVAILABLE:
            self._log_with_loguru("debug", request_id, message, extra_data)
        else:
            self._log_with_stdlib("debug", request_id, message, extra_data)

    def warning(self, request_id: str, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """记录警告级别日志"""
        if LOGURU_AVAILABLE:
            self._log_with_loguru("warning", request_id, message, extra_data)
        else:
            self._log_with_stdlib("warning", request_id, message, extra_data)

    def error(self, request_id: str, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """记录错误级别日志"""
        if LOGURU_AVAILABLE:
            self._log_with_loguru("error", request_id, message, extra_data)
        else:
            self._log_with_stdlib("error", request_id, message, extra_data)

    def exception(self, request_id: str, message: str, exc_info: Optional[Exception] = None,
                  extra_data: Optional[Dict[str, Any]] = None):
        """记录异常日志"""
        if LOGURU_AVAILABLE:
            if exc_info:
                logger.opt(exception=exc_info).error(message, request_id=request_id, **extra_data) if extra_data else logger.opt(exception=exc_info).error(message, request_id=request_id)
            else:
                self.error(request_id, message, extra_data)
        else:
            formatted_message = self._format_message(request_id, message, extra_data)
            self.logger.error(formatted_message, exc_info=exc_info, extra={'request_id': request_id})

class GraphLogger:
    """LangGraph执行追踪日志器"""

    def __init__(self, request_logger: RequestLogger):
        self.request_logger = request_logger

    def log_graph_start(self, request_id: str, initial_state: Dict[str, Any]):
        """记录Graph开始执行"""
        self.request_logger.info(
            request_id,
            "LangGraph执行开始",
            {
                "event": "graph_start",
                "user_input": initial_state.get("user_input", ""),
                "has_images": bool(initial_state.get("image_data")),
                "message_count": len(initial_state.get("messages", [])),
                "stream": "stream_tokens" in initial_state
            }
        )

    def log_graph_end(self, request_id: str, final_state: Dict[str, Any], execution_time: float):
        """记录Graph执行完成"""
        self.request_logger.info(
            request_id,
            "LangGraph执行完成",
            {
                "event": "graph_end",
                "execution_time_seconds": execution_time,
                "intent": final_state.get("intent", "unknown"),
                "intent_confidence": final_state.get("intent_confidence", 0.0),
                "response_type": final_state.get("response_type", "unknown"),
                "response_length": len(final_state.get("response", "")),
                "has_generated_code": bool(final_state.get("generated_code")),
                "has_image_analysis": bool(final_state.get("image_analysis")),
                "mcp_results_count": len(final_state.get("mcp_results", [])),
                "code_match_score": final_state.get("code_match_score")
            }
        )

    def log_node_start(self, request_id: str, node_name: str, state_before: Dict[str, Any]):
        """记录节点开始执行"""
        self.request_logger.debug(
            request_id,
            f"节点执行开始: {node_name}",
            {
                "event": "node_start",
                "node": node_name,
                "current_intent": state_before.get("intent", ""),
                "has_image_data": bool(state_before.get("image_data")),
                "has_code_query": bool(state_before.get("code_query"))
            }
        )

    def log_node_end(self, request_id: str, node_name: str, state_after: Dict[str, Any],
                    execution_time: float, success: bool = True, error_msg: Optional[str] = None):
        """记录节点执行完成"""
        log_data = {
            "event": "node_end",
            "node": node_name,
            "execution_time_seconds": execution_time,
            "success": success,
            "new_intent": state_after.get("intent", ""),
            "intent_confidence": state_after.get("intent_confidence", 0.0)
        }

        if not success:
            log_data["error"] = error_msg

        if node_name == "intent_classifier":
            log_data["detected_intent"] = state_after.get("intent")
            log_data["confidence_score"] = state_after.get("intent_confidence")
        elif node_name == "code_generation":
            log_data["code_generated"] = bool(state_after.get("generated_code"))
            log_data["mcp_results_count"] = len(state_after.get("mcp_results", []))
            log_data["code_match_score"] = state_after.get("code_match_score")
        elif node_name == "image_recognition":
            log_data["image_analysis_done"] = bool(state_after.get("image_analysis"))
            log_data["image_count"] = len(state_after.get("image_data", []))

        log_level = self.request_logger.info if success else self.request_logger.error
        log_level(
            request_id,
            f"节点执行完成: {node_name}",
            log_data
        )

# 全局日志器实例
request_logger = RequestLogger()
graph_logger = GraphLogger(request_logger)

def generate_request_id() -> str:
    """生成请求ID"""
    return f"req_{uuid.uuid4().hex[:16]}"

def get_logger() -> RequestLogger:
    """获取全局日志器实例"""
    return request_logger

def get_graph_logger() -> GraphLogger:
    """获取Graph日志器实例"""
    return graph_logger