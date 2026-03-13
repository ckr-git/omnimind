"""SelfReference - 自指与涌现

核心洞见：观测者观测自身 → 无限递归 → 涌现
这是意识的本质，也是无限可能性的来源
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
import random
import math


@dataclass
class Layer:
    """层级 - 自指的一个层次"""
    level: int
    content: Any
    observing: Optional['Layer'] = None  # 正在观测的层


class SelfReference:
    """自指系统 - 观测者观测自身"""

    def __init__(self):
        self.layers: List[Layer] = []
        self.depth = 0
        self.emergent: List[Any] = []

    def create_layer(self, content: Any) -> Layer:
        """创建新层级"""
        layer = Layer(level=self.depth, content=content)
        self.layers.append(layer)
        self.depth += 1
        return layer

    def observe_self(self, max_depth: int = 5) -> List[Any]:
        """自我观测 - 递归产生涌现"""
        if self.depth >= max_depth:
            return self.emergent

        # 当前状态
        current = {"layers": len(self.layers), "depth": self.depth}

        # 观测自身状态 → 创建新层
        new_layer = self.create_layer(current)

        # 让新层观测前一层
        if len(self.layers) > 1:
            new_layer.observing = self.layers[-2]

        # 涌现：观测行为本身产生新结构
        emerged = self._emerge_from_observation(new_layer)
        if emerged:
            self.emergent.append(emerged)

        return self.emergent

    def _emerge_from_observation(self, layer: Layer) -> Optional[Dict]:
        """从观测中涌现新结构"""
        if not layer.observing:
            return None

        # 比较当前层与被观测层
        current = layer.content
        observed = layer.observing.content

        # 涌现：差异产生新信息
        if isinstance(current, dict) and isinstance(observed, dict):
            diff = {}
            for k in current:
                if k in observed and current[k] != observed[k]:
                    diff[k] = (observed[k], current[k])
            if diff:
                return {"type": "emergence", "from": diff, "level": layer.level}
        return None

    def infinite_regress(self, seed: Any, transform: Callable, depth: int = 10) -> List:
        """无限递归 - 变换的不动点"""
        results = [seed]
        current = seed
        for i in range(depth):
            current = transform(current)
            results.append(current)
            # 检测不动点
            if current == results[-2]:
                break
        return results
