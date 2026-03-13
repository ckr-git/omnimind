"""主控Agent - Omnimind核心"""

from typing import Optional, List, Dict
from ..core.base import BaseAgent
from ..core.message import Message, MessageType
from ..llm import LLMProvider


class MasterAgent(BaseAgent):
    """主控Agent - Omnimind核心大脑"""

    def __init__(self, name: str = "OMNIMIND"):
        super().__init__(name, "Core Controller")
        self.llm: Optional[LLMProvider] = None
        self.sub_agents: Dict[str, BaseAgent] = {}
        self.task_queue: List[Dict] = []

    def set_llm(self, llm: LLMProvider):
        self.llm = llm

    def add_sub_agent(self, agent: BaseAgent):
        """添加子Agent"""
        self.sub_agents[agent.name] = agent

    async def delegate(self, task: str, agent_name: str) -> Message:
        """委派任务给子Agent"""
        agent = self.sub_agents.get(agent_name)
        if not agent:
            return Message(content="Agent not found", type=MessageType.ERROR, sender=self.name)
        msg = Message(content=task, type=MessageType.USER, sender=self.name)
        thought = await agent.think(msg)
        return await agent.act(thought)

    async def think(self, input_msg: Message) -> Message:
        """分析任务，决定委派给哪个子Agent"""
        self.add_message(input_msg)
        task = str(input_msg.content)

        # 简单路由逻辑
        agent_name = None
        for name in self.sub_agents:
            agent_name = name
            break

        return Message(
            content={"task": task, "delegate_to": agent_name},
            type=MessageType.AGENT,
            sender=self.name
        )

    async def act(self, thought: Message) -> Optional[Message]:
        """执行委派"""
        data = thought.content
        if isinstance(data, dict) and data.get("delegate_to"):
            return await self.delegate(data["task"], data["delegate_to"])
        return thought
