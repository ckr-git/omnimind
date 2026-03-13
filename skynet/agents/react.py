"""ReAct Agent - 推理与行动交替循环"""

from typing import Optional, List, Dict
from ..core.base import BaseAgent
from ..core.message import Message, MessageType
from ..tools.base import BaseTool
from ..llm import LLMProvider


class ReActAgent(BaseAgent):
    """ReAct: 推理-行动循环Agent"""

    def __init__(self, name: str, description: str = ""):
        super().__init__(name, description)
        self.llm: Optional[LLMProvider] = None
        self._tools: Dict[str, BaseTool] = {}
        self.max_steps = 10
        self.trace: List[Dict] = []

    def set_llm(self, llm: LLMProvider):
        self.llm = llm

    def add_tool(self, tool: BaseTool):
        self._tools[tool.name] = tool

    def _get_tools_desc(self) -> str:
        """获取工具描述"""
        lines = []
        for name, tool in self._tools.items():
            lines.append(f"- {name}: {tool.description}")
        return "\n".join(lines)

    async def think(self, input_msg: Message) -> Message:
        """推理阶段"""
        self.add_message(input_msg)
        self.trace = []

        if not self.llm:
            return Message(
                content="No LLM",
                type=MessageType.ERROR,
                sender=self.name
            )

        tools_desc = self._get_tools_desc()
        prompt = f"""Task: {input_msg.content}

Available tools:
{tools_desc}

Think step by step. Output:
Thought: [reasoning]
Action: [tool_name] or FINISH
"""
        messages = [{"role": "user", "content": prompt}]
        response = await self.llm.chat(messages, "")
        self.trace.append({"thought": response})

        return Message(
            content=response,
            type=MessageType.AGENT,
            sender=self.name
        )

    async def act(self, thought: Message) -> Optional[Message]:
        """行动阶段"""
        return thought
