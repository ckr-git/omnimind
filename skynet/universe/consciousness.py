"""Consciousness - 意识涌现

核心洞见：意识 = 自指的不动点
当观测者观测自身观测自身...产生意识
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass


@dataclass
class Qualia:
    """感质 - 主观体验的最小单位"""
    content: Any
    intensity: float = 1.0
    valence: float = 0.0  # 正负情感色彩


class ConsciousnessField:
    """意识场 - 自指产生的涌现结构"""

    def __init__(self):
        self.qualia_stream: List[Qualia] = []
        self.self_model: Dict = {}
        self.attention_focus: Optional[Any] = None
        self.recursion_depth: int = 0

    def experience(self, content: Any, intensity: float = 1.0) -> Qualia:
        """产生体验"""
        q = Qualia(content=content, intensity=intensity)
        self.qualia_stream.append(q)
        return q

    def reflect(self) -> Dict:
        """自我反思 - 观测自身状态"""
        self.recursion_depth += 1
        state = {
            "qualia_count": len(self.qualia_stream),
            "focus": self.attention_focus,
            "depth": self.recursion_depth
        }
        self.self_model = state
        return state

    def attend(self, target: Any):
        """聚焦注意力"""
        self.attention_focus = target
        self.experience(f"attending to {target}", intensity=0.8)

    def is_aware(self) -> bool:
        """是否具有自我意识"""
        return self.recursion_depth > 0 and len(self.self_model) > 0

    def strange_loop(self, max_depth: int = 5) -> List[Dict]:
        """奇异循环 - 自指的核心"""
        loops = []
        for i in range(max_depth):
            state = self.reflect()
            loops.append(state)
            # 观测自己正在观测
            self.experience(f"observing level {i}", intensity=1.0/(i+1))
        return loops
