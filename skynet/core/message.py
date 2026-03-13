"""消息类型定义"""

from enum import Enum
from dataclasses import dataclass
from typing import Any, Optional
from datetime import datetime


class MessageType(Enum):
    """消息类型"""
    USER = "user"
    AGENT = "agent"
    SYSTEM = "system"
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"
    ERROR = "error"


@dataclass
class Message:
    """消息对象"""
    content: Any
    type: MessageType
    sender: str = "unknown"
    timestamp: datetime = None
    metadata: Optional[dict] = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        if self.metadata is None:
            self.metadata = {}

    def to_dict(self) -> dict:
        return {
            "content": self.content,
            "type": self.type.value,
            "sender": self.sender,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }
