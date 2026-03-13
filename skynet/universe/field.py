"""Field - 场与相互作用

场 = 空间中每点的可能性分布
相互作用 = 场之间的影响
"""

from typing import Dict, List, Callable, Any, Tuple
from dataclasses import dataclass, field
import math


@dataclass
class Field:
    """场 - 可能性的空间分布"""
    name: str
    values: Dict[Tuple, float] = field(default_factory=dict)

    def set_value(self, position: Tuple, value: float):
        self.values[position] = value

    def get_value(self, position: Tuple) -> float:
        return self.values.get(position, 0.0)

    def gradient(self, position: Tuple) -> List[float]:
        """计算梯度"""
        dims = len(position)
        grad = []
        for i in range(dims):
            pos_plus = list(position)
            pos_minus = list(position)
            pos_plus[i] += 1
            pos_minus[i] -= 1
            diff = self.get_value(tuple(pos_plus)) - self.get_value(tuple(pos_minus))
            grad.append(diff / 2.0)
        return grad


@dataclass
class Interaction:
    """相互作用 - 场之间的影响"""
    source: str
    target: str
    strength: float = 1.0
    rule: Callable = None


class FieldSpace:
    """场空间 - 管理多个场及其相互作用"""

    def __init__(self):
        self.fields: Dict[str, Field] = {}
        self.interactions: List[Interaction] = []

    def add_field(self, name: str) -> Field:
        """添加场"""
        f = Field(name=name)
        self.fields[name] = f
        return f

    def add_interaction(self, source: str, target: str, strength: float = 1.0):
        """添加相互作用"""
        self.interactions.append(Interaction(source, target, strength))

    def evolve(self):
        """演化 - 应用相互作用"""
        for inter in self.interactions:
            src = self.fields.get(inter.source)
            tgt = self.fields.get(inter.target)
            if src and tgt:
                for pos, val in src.values.items():
                    influence = val * inter.strength
                    old = tgt.get_value(pos)
                    tgt.set_value(pos, old + influence)
