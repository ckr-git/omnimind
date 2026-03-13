"""工具Agent - 能够调用工具的智能Agent"""

from typing import Optional, List, Dict
from ..core.base import BaseAgent
from ..core.message import Message, MessageType
from ..tools.base import BaseTool, ToolResult
from ..llm import LLMProvider


class ToolAgent(BaseAgent):
    """能够调用工具的Agent"""

    def __init__(self, name: str, description: str = ""):
        super().__init__(name, description)
        self.llm: Optional[LLMProvider] = None
        self._tools: Dict[str, BaseTool] = {}

    def set_llm(self, llm: LLMProvider):
        self.llm = llm

    def add_tool(self, tool: BaseTool):
        self._tools[tool.name] = tool

    async def think(self, input_msg: Message) -> Message:
        """分析输入，决定调用哪个工具"""
        self.add_message(input_msg)
        content = str(input_msg.content).lower()

        for name, tool in self._tools.items():
            if name in content:
                return Message(
                    content={"tool": name, "input": input_msg.content},
                    type=MessageType.TOOL_CALL,
                    sender=self.name
                )

        return Message(
            content=input_msg.content,
            type=MessageType.AGENT,
            sender=self.name
        )

    async def act(self, thought: Message) -> Optional[Message]:
        """执行工具调用"""
        if thought.type == MessageType.TOOL_CALL:
            tool_name = thought.content.get("tool")
            tool = self._tools.get(tool_name)
            if tool:
                raw_input = thought.content.get("input", "")
                # 使用工具的参数解析
                parsed = tool.parse_input(raw_input)
                result = await tool.execute(**parsed)
                return Message(
                    content=result.data if result.success else result.error,
                    type=MessageType.TOOL_RESULT,
                    sender=self.name
                )
        return thought
