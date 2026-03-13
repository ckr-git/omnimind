"""世界模型 - 环境理解与预测"""

from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Entity:
    """实体"""
    name: str
    type: str
    properties: Dict
    relations: List[str]


class WorldModel:
    """世界模型 - 理解和预测环境"""

    def __init__(self):
        self.entities = {}
        self.relations = []
        self.states = {}
        self.causal_rules = []
        self.temporal_context = []

    def observe(self, observation: Dict):
        """观察并更新世界模型"""
        if "entity" in observation:
            self._update_entity(observation)
        if "relation" in observation:
            self._update_relation(observation)
        if "state" in observation:
            self._update_state(observation)

    def _update_entity(self, obs: Dict):
        """更新实体"""
        name = obs.get("entity")
        if name:
            self.entities[name] = {
                "type": obs.get("type", "unknown"),
                "properties": obs.get("properties", {}),
                "last_seen": datetime.now().isoformat()
            }

    def _update_relation(self, obs: Dict):
        """更新关系"""
        rel = obs.get("relation")
        if rel:
            self.relations.append(rel)

    def _update_state(self, obs: Dict):
        """更新状态"""
        key = obs.get("state_key", "default")
        self.states[key] = obs.get("state_value")

    def predict(self, action: str) -> Dict:
        """预测行动结果"""
        for rule in self.causal_rules:
            if rule.get("cause") == action:
                return {"effect": rule.get("effect"), "confidence": 0.7}
        return {"effect": "unknown", "confidence": 0.3}

    def query(self, entity_name: str) -> Optional[Dict]:
        """查询实体信息"""
        return self.entities.get(entity_name)
