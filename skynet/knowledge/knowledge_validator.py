"""知识验证器 - 验证知识的正确性、检测冲突"""

from typing import List, Dict, Optional, Tuple
from .knowledge_schema import KnowledgeItem, KnowledgeLevel


class KnowledgeValidator:
    """知识验证器"""

    def __init__(self):
        # 反义词对
        self.antonyms = {
            "hot": "cold", "cold": "hot",
            "big": "small", "small": "big",
            "fast": "slow", "slow": "fast",
            "true": "false", "false": "true",
            "yes": "no", "no": "yes",
            "高": "低", "低": "高",
            "大": "小", "小": "大",
            "快": "慢", "慢": "快",
        }
        # 否定词
        self.negations = ["not", "no", "never", "cannot", "不", "没有", "无法"]

    def check_contradiction(self, new_fact: str, existing_facts: List[str]) -> Optional[Dict]:
        """检测新知识是否与已有知识矛盾"""
        new_lower = new_fact.lower()

        for existing in existing_facts:
            existing_lower = existing.lower()

            # 检测直接否定
            if self._is_direct_negation(new_lower, existing_lower):
                return {
                    "type": "direct_negation",
                    "new": new_fact,
                    "existing": existing,
                }

            # 检测反义词冲突
            conflict = self._check_antonym_conflict(new_lower, existing_lower)
            if conflict:
                return {
                    "type": "antonym_conflict",
                    "new": new_fact,
                    "existing": existing,
                    "detail": conflict,
                }

        return None

    def _is_direct_negation(self, s1: str, s2: str) -> bool:
        """检测是否为直接否定"""
        for neg in self.negations:
            if neg in s1 and neg not in s2:
                base1 = s1.replace(neg, "").strip()
                if self._similar_content(base1, s2):
                    return True
            if neg in s2 and neg not in s1:
                base2 = s2.replace(neg, "").strip()
                if self._similar_content(s1, base2):
                    return True
        return False

    def _similar_content(self, s1: str, s2: str) -> bool:
        """检测内容相似度"""
        words1 = set(s1.split())
        words2 = set(s2.split())
        if not words1 or not words2:
            return False
        overlap = len(words1 & words2)
        return overlap / min(len(words1), len(words2)) > 0.6

    def _check_antonym_conflict(self, s1: str, s2: str) -> Optional[str]:
        """检测反义词冲突"""
        words1 = s1.split()
        words2 = s2.split()
        for w1 in words1:
            if w1 in self.antonyms:
                antonym = self.antonyms[w1]
                if antonym in words2:
                    if self._similar_content(
                        s1.replace(w1, ""),
                        s2.replace(antonym, "")
                    ):
                        return f"{w1} vs {antonym}"
        return None

    def validate(self, fact: str, existing: List[str]) -> Tuple[bool, Optional[Dict]]:
        """验证知识是否可以添加"""
        contradiction = self.check_contradiction(fact, existing)
        if contradiction:
            return False, contradiction
        return True, None
