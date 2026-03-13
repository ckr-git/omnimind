"""元认知系统 - 自我监控与调整"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class CognitiveState:
    """认知状态"""
    confidence: float = 0.5
    uncertainty: float = 0.5
    attention_level: float = 0.7
    cognitive_load: float = 0.3
    reasoning_depth: int = 1


class MetaCognition:
    """元认知系统 - 思考关于思考"""

    def __init__(self):
        self.state = CognitiveState()
        self.performance_history = []
        self.error_patterns = {}
        self.strategy_effectiveness = {}
        self.self_model = {}

    def monitor(self, task: str, result: str) -> Dict:
        """监控认知过程"""
        assessment = {
            "task": task,
            "confidence": self._assess_confidence(result),
            "completeness": self._assess_completeness(result),
            "coherence": self._assess_coherence(result)
        }
        self.performance_history.append(assessment)
        return assessment

    def _assess_confidence(self, result: str) -> float:
        """评估置信度"""
        uncertain_words = ["maybe", "perhaps", "might", "possibly", "uncertain"]
        confident_words = ["definitely", "certainly", "clearly", "obviously"]
        result_lower = result.lower()
        uncertain_count = sum(1 for w in uncertain_words if w in result_lower)
        confident_count = sum(1 for w in confident_words if w in result_lower)
        base = 0.5
        return min(1.0, max(0.0, base + confident_count * 0.1 - uncertain_count * 0.1))

    def _assess_completeness(self, result: str) -> float:
        """评估完整性"""
        if len(result) < 20:
            return 0.3
        elif len(result) < 100:
            return 0.6
        return 0.8

    def _assess_coherence(self, result: str) -> float:
        """评估连贯性"""
        sentences = result.split('.')
        if len(sentences) < 2:
            return 0.5
        return min(1.0, 0.5 + len(sentences) * 0.05)

    def regulate(self) -> Dict:
        """自我调节"""
        if self.state.confidence < 0.3:
            return {"action": "seek_more_info", "reason": "low confidence"}
        if self.state.cognitive_load > 0.8:
            return {"action": "simplify", "reason": "high load"}
        if self.state.uncertainty > 0.7:
            return {"action": "verify", "reason": "high uncertainty"}
        return {"action": "proceed", "reason": "normal state"}

    def reflect(self) -> str:
        """自我反思"""
        if not self.performance_history:
            return "No performance data yet."
        recent = self.performance_history[-5:]
        avg_conf = sum(p["confidence"] for p in recent) / len(recent)
        avg_comp = sum(p["completeness"] for p in recent) / len(recent)
        return f"Recent performance: confidence={avg_conf:.2f}, completeness={avg_comp:.2f}"

    def assess_reasoning_quality(self, reasoning_results: list) -> Dict:
        """评估推理质量"""
        if not reasoning_results:
            return {"quality": 0.0, "issues": ["无推理结果"]}

        issues = []
        scores = []

        for r in reasoning_results:
            conf = r.get("confidence", 0.5)
            scores.append(conf)

            # 检测低置信度
            if conf < 0.5:
                issues.append(f"低置信度推理: {r.get('type', 'unknown')}")

        avg_score = sum(scores) / len(scores) if scores else 0.0

        # 检测推理多样性
        types = set(r.get("type", "") for r in reasoning_results)
        if len(types) < 2:
            issues.append("推理类型单一")

        return {
            "quality": avg_score,
            "reasoning_count": len(reasoning_results),
            "type_diversity": len(types),
            "issues": issues
        }

    def detect_uncertainty(self, response: str) -> Dict:
        """检测不确定性"""
        uncertain_cn = ["可能", "也许", "不确定", "大概", "或许"]
        uncertain_en = ["maybe", "perhaps", "might", "possibly"]

        response_lower = response.lower()
        cn_count = sum(1 for w in uncertain_cn if w in response)
        en_count = sum(1 for w in uncertain_en if w in response_lower)

        total = cn_count + en_count
        uncertainty = min(1.0, total * 0.2)

        return {
            "uncertainty": uncertainty,
            "uncertain_markers": total,
            "is_uncertain": uncertainty > 0.5
        }
