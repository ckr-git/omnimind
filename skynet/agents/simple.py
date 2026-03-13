"""简单Agent - 基础实现"""

from typing import Optional
from ..core.base import BaseAgent
from ..core.message import Message, MessageType


class SimpleAgent(BaseAgent):
    """简单Agent，直接响应"""

    def __init__(self, name: str, description: str = ""):
        super().__init__(name, description)
        self.response_handler = None
        self.llm = None

    def set_llm(self, llm):
        self.llm = llm

    def set_handler(self, handler: callable):
        """设置响应处理器"""
        self.response_handler = handler

    async def think(self, input_msg: Message) -> Message:
        """处理输入"""
        self.add_message(input_msg)
        return Message(
            content=input_msg.content,
            type=MessageType.AGENT,
            sender=self.name
        )

    async def act(self, thought: Message) -> Optional[Message]:
        """执行动作"""
        if self.response_handler:
            result = self.response_handler(thought.content)
            return Message(
                content=result,
                type=MessageType.AGENT,
                sender=self.name
            )
        return thought
