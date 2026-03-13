"""自主Agent - 具备自我反思和多步推理能力"""

from typing import Optional, List, Dict
from ..core.base import BaseAgent
from ..core.message import Message, MessageType
from ..memory.short_term import ShortTermMemory
from ..llm import LLMProvider


class AutonomousAgent(BaseAgent):
    """自主Agent，能够自我反思和多步推理"""

    def __init__(self, name: str, description: str = ""):
        super().__init__(name, description)
        self.llm: Optional[LLMProvider] = None
        self.memory = ShortTermMemory(capacity=50)
        self.max_iterations = 10
        self.current_goal = ""
        self.thoughts: List[str] = []
        self.actions: List[str] = []

    def set_llm(self, llm: LLMProvider):
        self.llm = llm

    SYSTEM_PROMPT = """You are an autonomous AI agent.
For each task, follow this loop:
1. THINK: Analyze the current situation
2. PLAN: Decide what to do next
3. ACT: Execute the action
4. REFLECT: Evaluate the result
5. Repeat until goal is achieved

Output format:
THOUGHT: [your reasoning]
ACTION: [action to take]
RESULT: [expected outcome]"""

    async def think(self, input_msg: Message) -> Message:
        """多步推理思考"""
        self.add_message(input_msg)
        self.current_goal = str(input_msg.content)
        self.thoughts = []

        if not self.llm:
            return Message(
                content="No LLM",
                type=MessageType.ERROR,
                sender=self.name
            )

        # 调用LLM进行推理
        prompt = f"Goal: {self.current_goal}\nThink step by step."
        messages = [{"role": "user", "content": prompt}]
        response = await self.llm.chat(messages, self.SYSTEM_PROMPT)
        self.thoughts.append(response)

        return Message(
            content={"goal": self.current_goal, "thought": response},
            type=MessageType.AGENT,
            sender=self.name
        )

    async def act(self, thought: Message) -> Optional[Message]:
        """执行并反思"""
        return thought
