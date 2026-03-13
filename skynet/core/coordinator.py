"""多Agent协调器"""

from typing import Dict, List
from ..core.base import BaseAgent
from ..core.message import Message, MessageType


class Coordinator:
    """协调多个Agent协同工作"""

    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.workflow: List[str] = []

    def add_agent(self, agent: BaseAgent):
        """添加Agent"""
        self.agents[agent.name] = agent

    def set_workflow(self, agent_names: List[str]):
        """设置工作流顺序"""
        self.workflow = agent_names

    async def execute(self, input_msg: Message) -> Message:
        """按工作流顺序执行"""
        current = input_msg

        for agent_name in self.workflow:
            agent = self.agents.get(agent_name)
            if not agent:
                continue

            thought = await agent.think(current)
            result = await agent.act(thought)

            if result:
                current = result

        return current
