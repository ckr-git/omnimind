"""命令行接口"""

import asyncio
from ..core import Engine, Message, MessageType


class CLI:
    """命令行交互接口"""

    def __init__(self, engine: Engine):
        self.engine = engine
        self.current_agent = None
        self._running = False

    def set_agent(self, name: str):
        """设置当前交互的Agent"""
        self.current_agent = name

    async def process(self, user_input: str) -> str:
        """处理用户输入"""
        if not self.current_agent:
            return "Error: No agent selected"

        msg = Message(
            content=user_input,
            type=MessageType.USER,
            sender="cli_user"
        )

        result = await self.engine.dispatch(msg, self.current_agent)
        return str(result.content) if result else "No response"

    async def run(self):
        """运行交互循环"""
        self._running = True
        print("=== OMNIMIND CLI ===")
        print("Type 'exit' to quit\n")

        while self._running:
            try:
                user_input = input("> ")
                if user_input.lower() == "exit":
                    self._running = False
                    break
                response = await self.process(user_input)
                print(f"< {response}\n")
            except KeyboardInterrupt:
                self._running = False
                break
