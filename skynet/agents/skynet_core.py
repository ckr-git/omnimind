"""Omnimind核心 - 整合所有能力"""

from typing import Optional, List
from ..core.base import BaseAgent
from ..core.message import Message, MessageType
from ..core.mind import Omnimind


class OmnimindCore(BaseAgent):
    """Omnimind核心Agent - 统一使用 Omnimind 作为主脑"""

    def __init__(self):
        super().__init__("OMNIMIND", "Core AI")
        self.mind = Omnimind(dim=64)
        self.goals: List[str] = []
        self.mode = "chat"  # chat, task, reason

    def set_mode(self, mode: str):
        """设置运行模式"""
        if mode in ["chat", "task", "reason"]:
            self.mode = mode

    async def think(self, input_msg: Message) -> Message:
        self.add_message(input_msg)
        text = str(input_msg.content)

        # 检查模式切换命令
        if text.lower().startswith("mode "):
            new_mode = text[5:].strip()
            self.set_mode(new_mode)
            return Message(
                content=f"Mode switched to: {self.mode}",
                type=MessageType.AGENT,
                sender=self.name
            )

        # 使用 Omnimind 作为主脑
        response = self.mind.think(text)
        return Message(content=response, type=MessageType.AGENT, sender=self.name)

    async def act(self, thought: Message) -> Optional[Message]:
        return thought
