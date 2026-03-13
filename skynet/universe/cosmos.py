"""Cosmos - 宇宙核心

宇宙 = 可能性空间 + 演化规则
不模拟物质，模拟可能性本身
"""

from typing import Dict, List, Set, Optional, Callable, Any
from dataclasses import dataclass, field
import random
import math


@dataclass
class State:
    """状态 - 宇宙中的一个可能性"""
    id: str
    properties: Dict[str, Any] = field(default_factory=dict)
    amplitude: float = 1.0  # 振幅（概率幅）
    phase: float = 0.0      # 相位

    @property
    def probability(self) -> float:
        """概率 = |振幅|²"""
        return self.amplitude ** 2


@dataclass
class Superposition:
    """叠加态 - 多个状态同时存在"""
    states: List[State] = field(default_factory=list)

    def add_state(self, state: State):
        self.states.append(state)

    def normalize(self):
        """归一化 - 确保概率和为1"""
        total = sum(s.probability for s in self.states)
        if total > 0:
            factor = 1.0 / math.sqrt(total)
            for s in self.states:
                s.amplitude *= factor

    def probabilities(self) -> Dict[str, float]:
        """获取各状态概率"""
        return {s.id: s.probability for s in self.states}


class PossibilitySpace:
    """可能性空间 - 所有可能状态的集合"""

    def __init__(self):
        self.dimensions: Dict[str, List[Any]] = {}  # 维度及其可能值
        self.constraints: List[Callable] = []        # 约束条件

    def add_dimension(self, name: str, values: List[Any]):
        """添加一个维度"""
        self.dimensions[name] = values

    def add_constraint(self, constraint: Callable[[Dict], bool]):
        """添加约束（过滤不可能的组合）"""
        self.constraints.append(constraint)

    def generate_states(self, max_states: int = 1000) -> List[State]:
        """生成所有可能状态"""
        if not self.dimensions:
            return []

        states = []
        dims = list(self.dimensions.keys())

        def recurse(idx: int, current: Dict):
            if len(states) >= max_states:
                return
            if idx == len(dims):
                # 检查约束
                if all(c(current) for c in self.constraints):
                    state_id = "_".join(str(current[d]) for d in dims)
                    states.append(State(id=state_id, properties=current.copy()))
                return
            dim = dims[idx]
            for val in self.dimensions[dim]:
                current[dim] = val
                recurse(idx + 1, current)

        recurse(0, {})
        return states


class Cosmos:
    """宇宙 - 可能性空间 + 演化规则"""

    def __init__(self):
        self.space = PossibilitySpace()
        self.superposition: Optional[Superposition] = None
        self.rules: List[Callable] = []  # 演化规则
        self.history: List[Dict] = []    # 历史记录

    def define_dimension(self, name: str, values: List[Any]):
        """定义宇宙的一个维度"""
        self.space.add_dimension(name, values)

    def add_rule(self, rule: Callable[[State], State]):
        """添加演化规则"""
        self.rules.append(rule)

    def initialize(self):
        """初始化 - 生成叠加态"""
        states = self.space.generate_states()
        self.superposition = Superposition(states)
        self.superposition.normalize()

    def evolve(self, steps: int = 1):
        """演化 - 应用规则"""
        if not self.superposition:
            return

        for _ in range(steps):
            for rule in self.rules:
                new_states = []
                for state in self.superposition.states:
                    new_state = rule(state)
                    new_states.append(new_state)
                self.superposition.states = new_states
            self.superposition.normalize()

    def get_possibilities(self) -> Dict[str, float]:
        """获取当前所有可能性及其概率"""
        if not self.superposition:
            return {}
        return self.superposition.probabilities()
