"""Observer - 观测者

观测 = 坍缩 = 从可能性中选择现实
观测者不是被动的，观测行为本身创造现实
"""

from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
import random
import math

from .cosmos import State, Superposition, Cosmos


@dataclass
class Observation:
    """观测结果"""
    observed_state: State
    probability: float
    collapsed_from: int  # 从多少个可能性中坍缩
    observer_id: str = ""


class Observer:
    """观测者 - 坍缩机制"""

    def __init__(self, observer_id: str = "default"):
        self.id = observer_id
        self.observations: List[Observation] = []
        self.bias: Dict[str, float] = {}  # 观测偏好

    def set_bias(self, state_property: str, preferred_value: Any, strength: float = 0.5):
        """设置观测偏好 - 影响坍缩概率"""
        self.bias[f"{state_property}:{preferred_value}"] = strength

    def _apply_bias(self, state: State) -> float:
        """应用偏好到状态概率"""
        multiplier = 1.0
        for key, strength in self.bias.items():
            prop, val = key.split(":", 1)
            if prop in state.properties:
                if str(state.properties[prop]) == val:
                    multiplier *= (1.0 + strength)
        return state.probability * multiplier

    def observe(self, cosmos: Cosmos) -> Optional[Observation]:
        """观测 - 导致叠加态坍缩"""
        if not cosmos.superposition or not cosmos.superposition.states:
            return None

        states = cosmos.superposition.states
        num_possibilities = len(states)

        # 计算带偏好的概率
        weighted = [(s, self._apply_bias(s)) for s in states]
        total = sum(w for _, w in weighted)

        if total == 0:
            return None

        # 概率采样坍缩
        r = random.random() * total
        cumulative = 0.0
        chosen = states[0]

        for state, weight in weighted:
            cumulative += weight
            if r <= cumulative:
                chosen = state
                break

        # 记录观测
        obs = Observation(
            observed_state=chosen,
            probability=chosen.probability,
            collapsed_from=num_possibilities,
            observer_id=self.id
        )
        self.observations.append(obs)

        return obs

    def partial_observe(self, cosmos: Cosmos, dimension: str) -> Dict[Any, float]:
        """部分观测 - 只观测某个维度，不完全坍缩"""
        if not cosmos.superposition:
            return {}

        # 按维度值分组计算概率
        dim_probs: Dict[Any, float] = {}
        for state in cosmos.superposition.states:
            val = state.properties.get(dimension)
            if val is not None:
                prob = self._apply_bias(state)
                dim_probs[val] = dim_probs.get(val, 0) + prob

        # 归一化
        total = sum(dim_probs.values())
        if total > 0:
            dim_probs = {k: v/total for k, v in dim_probs.items()}

        return dim_probs
