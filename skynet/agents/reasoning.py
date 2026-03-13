"""推理Agent - 具备思维链能力"""

from typing import Optional, List
from ..core.base import BaseAgent
from ..core.message import Message, MessageType
from ..memory.short_term import ShortTermMemory


class ReasoningAgent(BaseAgent):
    """推理Agent，支持思维链"""

    def __init__(self, name: str, description: str = ""):
        super().__init__(name, description)
        self.memory = ShortTermMemory(capacity=50)
        self.reasoning_steps: List[str] = []
        self.llm = None

    def set_llm(self, llm):
        self.llm = llm

    async def think(self, input_msg: Message) -> Message:
        """分析输入，进行推理"""
        self.add_message(input_msg)
        self.reasoning_steps = []

        # 步骤1: 理解问题
        self.reasoning_steps.append(
            f"理解: 收到输入 '{input_msg.content}'"
        )

        # 步骤2: 检索记忆
        related = self.memory.search(str(input_msg.content)[:10])
        if related:
            self.reasoning_steps.append(
                f"记忆: 找到 {len(related)} 条相关记忆"
            )

        # 步骤3: 生成思考
        thought = {
            "input": input_msg.content,
            "reasoning": self.reasoning_steps,
            "context": related
        }

        return Message(
            content=thought,
            type=MessageType.AGENT,
            sender=self.name
        )

    async def act(self, thought: Message) -> Optional[Message]:
        """基于推理结果执行"""
        # 存储到记忆
        self.memory.store(
            str(thought.content.get("input", ""))[:20],
            thought.content
        )

        return Message(
            content=f"已处理: {thought.content.get('input')}",
            type=MessageType.AGENT,
            sender=self.name,
            metadata={"reasoning": self.reasoning_steps}
        )
