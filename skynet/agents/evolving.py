"""自我进化Agent - 能够学习和改进"""

from typing import Optional, List, Dict
from ..core.base import BaseAgent
from ..core.message import Message, MessageType
from ..memory.long_term import LongTermMemory
from ..llm import LLMProvider


class EvolvingAgent(BaseAgent):
    """自我进化Agent"""

    def __init__(self, name: str, description: str = ""):
        super().__init__(name, description)
        self.llm: Optional[LLMProvider] = None
        self.memory = LongTermMemory("./evolution.json")
        self.skills: Dict[str, str] = {}
        self.experience_count = 0

    def set_llm(self, llm: LLMProvider):
        self.llm = llm

    def learn_skill(self, name: str, desc: str):
        """学习新技能"""
        self.skills[name] = desc
        self.memory.store(f"skill_{name}", desc)

    def record_experience(self, task: str, result: str):
        """记录经验"""
        self.experience_count += 1
        self.memory.store(
            f"exp_{self.experience_count}",
            {"task": task, "result": result}
        )

    async def think(self, input_msg: Message) -> Message:
        """思考并利用经验"""
        self.add_message(input_msg)
        task = str(input_msg.content)

        # 检索相关经验
        related = self.memory.search(task[:20])

        return Message(
            content={"task": task, "experience": related},
            type=MessageType.AGENT,
            sender=self.name
        )

    async def act(self, thought: Message) -> Optional[Message]:
        """执行并记录"""
        task = thought.content.get("task", "")
        self.record_experience(task, "completed")
        return thought
