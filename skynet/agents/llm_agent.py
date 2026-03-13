"""LLM Agent - 可接入外部大模型"""

from typing import Optional, Callable
from ..core.base import BaseAgent
from ..core.message import Message, MessageType


class LLMAgent(BaseAgent):
    """LLM Agent，支持接入外部大模型"""

    def __init__(self, name: str, description: str = ""):
        super().__init__(name, description)
        self._llm_client: Optional[Callable] = None
        self._system_prompt = ""

    def set_llm_client(self, client: Callable):
        """设置LLM客户端

        client 应该是一个接受 (messages, system_prompt) 的函数
        """
        self._llm_client = client

    def set_system_prompt(self, prompt: str):
        """设置系统提示词"""
        self._system_prompt = prompt

    async def think(self, input_msg: Message) -> Message:
        """调用LLM进行思考"""
        self.add_message(input_msg)

        if not self._llm_client:
            return Message(
                content="No LLM client configured",
                type=MessageType.ERROR,
                sender=self.name
            )

        # 构建消息历史
        messages = [
            {"role": "user", "content": str(input_msg.content)}
        ]

        try:
            response = await self._llm_client(
                messages,
                self._system_prompt
            )
            return Message(
                content=response,
                type=MessageType.AGENT,
                sender=self.name
            )
        except Exception as e:
            return Message(
                content=f"LLM error: {e}",
                type=MessageType.ERROR,
                sender=self.name
            )

    async def act(self, thought: Message) -> Optional[Message]:
        """返回LLM响应"""
        return thought
