"""反应式Agent - 支持工具调用"""

from typing import Optional, List
from ..core.base import BaseAgent
from ..core.message import Message, MessageType
from ..tools.base import BaseTool, ToolResult


class ReactiveAgent(BaseAgent):
    """反应式Agent，支持工具调用"""

    def __init__(self, name: str, description: str = ""):
        super().__init__(name, description)
        self._tools: List[BaseTool] = []
        self.llm = None

    def set_llm(self, llm):
        self.llm = llm

    def add_tool(self, tool: BaseTool):
        """添加工具"""
        self._tools.append(tool)

    async def think(self, input_msg: Message) -> Message:
        """分析输入，决定是否需要调用工具"""
        self.add_message(input_msg)

        # 简单的意图识别
        content = str(input_msg.content).lower()

        for tool in self._tools:
            if tool.name.lower() in content:
                return Message(
                    content={"tool": tool.name, "input": input_msg.content},
                    type=MessageType.TOOL_CALL,
                    sender=self.name
                )

        return Message(
            content=input_msg.content,
            type=MessageType.AGENT,
            sender=self.name
        )

    async def act(self, thought: Message) -> Optional[Message]:
        """执行动作或工具调用"""
        if thought.type == MessageType.TOOL_CALL:
            tool_name = thought.content.get("tool")
            for tool in self._tools:
                if tool.name == tool_name:
                    raw_input = thought.content.get("input", "")
                    parsed = tool.parse_input(raw_input)
                    result = await tool.execute(**parsed)
                    return Message(
                        content=result.data if result.success else result.error,
                        type=MessageType.TOOL_RESULT,
                        sender=self.name
                    )
        return thought
