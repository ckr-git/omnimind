"""核心引擎 - 协调Agent运行"""

from typing import Dict, List, Optional
from .base import BaseAgent
from .message import Message, MessageType


class Engine:
    """天网核心引擎"""

    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.message_queue: List[Message] = []
        self._running = False

    def register_agent(self, agent: BaseAgent):
        """注册Agent"""
        self.agents[agent.name] = agent

    def get_agent(self, name: str) -> Optional[BaseAgent]:
        """获取Agent"""
        return self.agents.get(name)

    async def dispatch(self, msg: Message, target: str):
        """分发消息到指定Agent"""
        agent = self.get_agent(target)
        if agent is None:
            return Message(
                content=f"Agent '{target}' not found",
                type=MessageType.ERROR,
                sender="engine"
            )

        thought = await agent.think(msg)
        result = await agent.act(thought)
        return result

    async def broadcast(self, msg: Message):
        """广播消息到所有Agent"""
        results = []
        for agent in self.agents.values():
            result = await self.dispatch(msg, agent.name)
            results.append(result)
        return results
