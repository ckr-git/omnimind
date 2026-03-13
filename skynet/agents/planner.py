"""任务规划Agent - 能够分解复杂任务"""

from typing import Optional, List
from ..core.base import BaseAgent
from ..core.message import Message, MessageType


class PlannerAgent(BaseAgent):
    """任务规划Agent"""

    def __init__(self, name: str, description: str = ""):
        super().__init__(name, description)
        self.current_plan: List[str] = []
        self.llm = None

    def set_llm(self, llm):
        self.llm = llm

    async def think(self, input_msg: Message) -> Message:
        """分解任务为步骤"""
        self.add_message(input_msg)
        task = str(input_msg.content)

        # 简单的任务分解逻辑
        self.current_plan = [
            f"1. 理解任务: {task[:30]}...",
            "2. 收集相关信息",
            "3. 制定执行方案",
            "4. 执行并验证",
            "5. 总结结果"
        ]

        return Message(
            content={"task": task, "plan": self.current_plan},
            type=MessageType.AGENT,
            sender=self.name
        )

    async def act(self, thought: Message) -> Optional[Message]:
        """返回规划结果"""
        plan = thought.content.get("plan", [])
        return Message(
            content="\n".join(plan),
            type=MessageType.AGENT,
            sender=self.name
        )
