"""基础Agent类"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from .message import Message, MessageType


class BaseAgent(ABC):
    """所有Agent的基类"""

    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.tools: Dict[str, callable] = {}
        self.history: List[Message] = []
        self._running = False

    def register_tool(self, name: str, func: callable):
        """注册工具"""
        self.tools[name] = func

    def add_message(self, message: Message):
        """添加消息到历史"""
        self.history.append(message)

    @abstractmethod
    async def think(self, input_msg: Message) -> Message:
        """思考并生成响应 - 子类必须实现"""
        pass

    @abstractmethod
    async def act(self, thought: Message) -> Optional[Message]:
        """执行动作 - 子类必须实现"""
        pass
