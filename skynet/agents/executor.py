"""执行Agent - 执行具体任务"""

from typing import Optional
from ..core.base import BaseAgent
from ..core.message import Message, MessageType


class ExecutorAgent(BaseAgent):
    """执行Agent"""

    def __init__(self, name: str, description: str = ""):
        super().__init__(name, description)
        self.executors = {}
        self.llm = None

    def set_llm(self, llm):
        self.llm = llm

    def register_executor(self, name: str, func: callable):
        """注册执行器"""
        self.executors[name] = func

    async def think(self, input_msg: Message) -> Message:
        """分析要执行的任务"""
        self.add_message(input_msg)
        return Message(
            content=input_msg.content,
            type=MessageType.AGENT,
            sender=self.name
        )

    async def act(self, thought: Message) -> Optional[Message]:
        """执行任务"""
        result = f"Executed: {thought.content}"
        return Message(
            content=result,
            type=MessageType.AGENT,
            sender=self.name
        )
