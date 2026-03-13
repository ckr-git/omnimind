"""Emergence - 涌现引擎

复杂性从简单规则中自发产生
不是设计复杂，而是让复杂自己长出来
"""

from typing import Dict, List, Set, Callable, Any, Optional
from dataclasses import dataclass, field
import random

from .cosmos import State, Cosmos


@dataclass
class Pattern:
    """涌现的模式"""
    id: str
    structure: Dict[str, Any]
    frequency: int = 0
    stability: float = 0.0


class EmergenceEngine:
    """涌现引擎 - 从简单规则产生复杂性"""

    def __init__(self):
        self.rules: List[Callable] = []
        self.patterns: Dict[str, Pattern] = {}
        self.history: List[Dict] = []

    def add_simple_rule(self, rule: Callable[[Dict], Dict]):
        """添加简单规则"""
        self.rules.append(rule)

    def detect_pattern(self, states: List[State]) -> List[Pattern]:
        """检测涌现的模式"""
        # 统计属性组合频率
        combos: Dict[str, int] = {}
        for state in states:
            key = str(sorted(state.properties.items()))
            combos[key] = combos.get(key, 0) + 1

        # 频率高的组合 = 涌现的模式
        new_patterns = []
        for combo, freq in combos.items():
            if freq >= 2:
                pid = f"pattern_{len(self.patterns)}"
                p = Pattern(id=pid, structure=eval(combo), frequency=freq)
                p.stability = freq / len(states)
                self.patterns[pid] = p
                new_patterns.append(p)

        return new_patterns

    def evolve_step(self, state: Dict) -> Dict:
        """单步演化 - 应用所有规则"""
        result = state.copy()
        for rule in self.rules:
            result = rule(result)
        return result

    def run_simulation(self, initial: Dict, steps: int = 100) -> List[Dict]:
        """运行模拟"""
        trajectory = [initial]
        current = initial

        for _ in range(steps):
            current = self.evolve_step(current)
            trajectory.append(current)
            self.history.append(current)

        return trajectory
