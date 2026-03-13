"""Evolution - 自我进化

核心：系统观测自身的观测模式，并改变它
不是被动学习，而是主动进化
"""

from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field


@dataclass
class Mutation:
    """变异 - 观测模式的改变"""
    target: str
    old_value: Any
    new_value: Any
    fitness: float = 0.0


class SelfEvolution:
    """自我进化引擎"""

    def __init__(self):
        self.mutations: List[Mutation] = []
        self.fitness_history: List[float] = []
        self.generation: int = 0

    def mutate(self, target: str, old_val: Any, new_val: Any) -> Mutation:
        """产生变异"""
        m = Mutation(target=target, old_value=old_val, new_value=new_val)
        self.mutations.append(m)
        return m

    def evaluate(self, mutation: Mutation, result: float):
        """评估变异的适应度"""
        mutation.fitness = result
        self.fitness_history.append(result)

    def select(self) -> List[Mutation]:
        """选择高适应度的变异"""
        sorted_m = sorted(self.mutations, key=lambda x: -x.fitness)
        return sorted_m[:3]

    def evolve(self) -> int:
        """进化一代"""
        self.generation += 1
        return self.generation

    def get_trend(self) -> str:
        """获取进化趋势"""
        if len(self.fitness_history) < 2:
            return "unknown"
        recent = self.fitness_history[-5:]
        if recent[-1] > recent[0]:
            return "improving"
        elif recent[-1] < recent[0]:
            return "declining"
        return "stable"
