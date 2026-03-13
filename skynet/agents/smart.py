"""智能Agent - 整合LLM的完整Agent"""

from typing import Optional, List
from ..core.base import BaseAgent
from ..core.message import Message, MessageType
from ..memory.short_term import ShortTermMemory
from ..llm import LLMProvider


class SmartAgent(BaseAgent):
    """智能Agent，具备LLM思考能力"""

    def __init__(self, name: str, description: str = ""):
        super().__init__(name, description)
        self.llm: Optional[LLMProvider] = None
        self.memory = ShortTermMemory(capacity=20)
        self.system_prompt = "You are a helpful AI assistant."

    def set_llm(self, llm: LLMProvider):
        """设置LLM提供者"""
        self.llm = llm

    def set_system_prompt(self, prompt: str):
        """设置系统提示"""
        self.system_prompt = prompt

    async def think(self, input_msg: Message) -> Message:
        """调用LLM思考"""
        self.add_message(input_msg)
        self.memory.store(str(len(self.history)), input_msg.content)

        if not self.llm:
            return Message(
                content="No LLM configured",
                type=MessageType.ERROR,
                sender=self.name
            )

        messages = [{"role": "user", "content": str(input_msg.content)}]
        response = await self.llm.chat(messages, self.system_prompt)

        return Message(
            content=response,
            type=MessageType.AGENT,
            sender=self.name
        )

    async def act(self, thought: Message) -> Optional[Message]:
        """返回思考结果"""
        return thought
