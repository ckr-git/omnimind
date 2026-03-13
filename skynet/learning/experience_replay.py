"""经验回放系统 - 基于遗忘曲线的智能复习机制"""

import math
import json
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from pathlib import Path


@dataclass
class MemoryItem:
    """记忆项 - 追踪单条知识的学习状态"""
    content: str                          # 知识内容
    created_at: str                       # 首次学习时间
    last_reviewed: str                    # 上次复习时间
    review_count: int = 0                 # 复习次数
    strength: float = 1.0                 # 记忆强度 (0-1)
    difficulty: float = 0.3              # 难度系数 (0-1)
    importance: float = 0.5              # 重要性 (0-1)
    category: str = ""                    # 知识类别
    success_rate: float = 1.0            # 复习成功率

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'MemoryItem':
        return cls(**data)


class ForgettingCurve:
    """遗忘曲线计算器 - 基于艾宾浩斯遗忘曲线"""

    def __init__(self, stability_factor: float = 0.9):
        """
        stability_factor: 记忆稳定性因子，越高遗忘越慢
        """
        self.stability_factor = stability_factor

    def retention(self, hours_elapsed: float, strength: float,
                  review_count: int) -> float:
        """
        计算记忆保持率

        公式: R = e^(-t / S)
        其中 S = stability_factor * strength * (1 + review_count * 0.5)
        """
        if hours_elapsed <= 0:
            return 1.0

        # 稳定性随复习次数和记忆强度增加
        stability = self.stability_factor * strength * (1 + review_count * 0.5)
        stability = max(stability, 0.1)  # 防止除零

        retention = math.exp(-hours_elapsed / (stability * 24))
        return max(0.0, min(1.0, retention))

    def optimal_review_time(self, strength: float, review_count: int,
                            target_retention: float = 0.7) -> float:
        """
        计算最佳复习时间（小时）

        当记忆保持率降到 target_retention 时复习效果最好
        """
        stability = self.stability_factor * strength * (1 + review_count * 0.5)
        stability = max(stability, 0.1)

        # 从 R = e^(-t/S) 反推 t = -S * ln(R)
        hours = -stability * 24 * math.log(target_retention)
        return max(1.0, hours)  # 至少1小时后


class ImportanceScorer:
    """重要性评估器"""

    def __init__(self):
        # 关键词权重
        self.keyword_weights = {
            # 核心概念
            "定义": 0.3, "是": 0.1, "definition": 0.3, "is": 0.1,
            # 因果关系
            "因为": 0.2, "所以": 0.2, "导致": 0.2,
            "because": 0.2, "therefore": 0.2, "causes": 0.2,
            # 规则
            "规则": 0.25, "必须": 0.2, "rule": 0.25, "must": 0.2,
            # 例外
            "除了": 0.15, "但是": 0.1, "except": 0.15, "but": 0.1,
        }

    def score(self, content: str, access_count: int = 0,
              linked_count: int = 0) -> float:
        """
        计算知识重要性

        考虑因素:
        1. 关键词权重
        2. 访问频率
        3. 关联知识数量
        """
        base_score = 0.3

        # 关键词加分
        content_lower = content.lower()
        keyword_bonus = 0.0
        for kw, weight in self.keyword_weights.items():
            if kw in content_lower:
                keyword_bonus += weight
        keyword_bonus = min(keyword_bonus, 0.4)

        # 访问频率加分
        access_bonus = min(access_count * 0.05, 0.2)

        # 关联知识加分
        link_bonus = min(linked_count * 0.03, 0.1)

        total = base_score + keyword_bonus + access_bonus + link_bonus
        return min(1.0, total)


class ReviewScheduler:
    """复习调度器 - 决定何时复习什么"""

    def __init__(self, forgetting_curve: ForgettingCurve):
        self.curve = forgetting_curve

    def get_review_priority(self, item: MemoryItem) -> float:
        """
        计算复习优先级

        优先级 = 重要性 * (1 - 当前保持率) * 难度系数
        """
        now = datetime.now()
        last = datetime.fromisoformat(item.last_reviewed)
        hours_elapsed = (now - last).total_seconds() / 3600

        retention = self.curve.retention(
            hours_elapsed, item.strength, item.review_count
        )

        # 保持率越低，越需要复习
        urgency = 1.0 - retention

        # 重要且困难的优先
        priority = item.importance * urgency * (0.5 + item.difficulty * 0.5)

        return priority

    def select_for_review(self, items: List[MemoryItem],
                          count: int = 5) -> List[MemoryItem]:
        """选择需要复习的记忆项"""
        if not items:
            return []

        # 计算优先级并排序
        scored = [(item, self.get_review_priority(item)) for item in items]
        scored.sort(key=lambda x: -x[1])

        # 返回优先级最高的
        return [item for item, _ in scored[:count]]


class ExperienceReplay:
    """经验回放系统 - 核心类"""

    def __init__(self, storage_path: str = "./experience_replay.json"):
        self.storage_path = Path(storage_path)
        self.memories: Dict[str, MemoryItem] = {}
        self.curve = ForgettingCurve()
        self.scorer = ImportanceScorer()
        self.scheduler = ReviewScheduler(self.curve)
        self._load()

    def _load(self):
        """加载持久化数据"""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for key, item_data in data.items():
                        self.memories[key] = MemoryItem.from_dict(item_data)
            except (json.JSONDecodeError, KeyError):
                pass

    def _save(self):
        """保存到文件"""
        data = {k: v.to_dict() for k, v in self.memories.items()}
        with open(self.storage_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _generate_key(self, content: str) -> str:
        """生成记忆键"""
        # 简单哈希
        return f"mem_{hash(content) % 100000000}"

    def add(self, content: str, category: str = "",
            importance: Optional[float] = None) -> str:
        """
        添加新知识到经验池

        Returns: 记忆键
        """
        key = self._generate_key(content)
        now = datetime.now().isoformat()

        # 如果已存在，更新而非覆盖
        if key in self.memories:
            item = self.memories[key]
            item.review_count += 1
            item.last_reviewed = now
            item.strength = min(1.0, item.strength + 0.1)
        else:
            # 计算重要性
            if importance is None:
                importance = self.scorer.score(content)

            item = MemoryItem(
                content=content,
                created_at=now,
                last_reviewed=now,
                importance=importance,
                category=category
            )
            self.memories[key] = item

        self._save()
        return key

    def get_review_batch(self, count: int = 5) -> List[MemoryItem]:
        """获取需要复习的知识批次"""
        items = list(self.memories.values())
        return self.scheduler.select_for_review(items, count)

    def review_success(self, key: str):
        """标记复习成功"""
        if key not in self.memories:
            return
        item = self.memories[key]
        item.review_count += 1
        item.last_reviewed = datetime.now().isoformat()
        # 成功复习增强记忆
        item.strength = min(1.0, item.strength + 0.15)
        # 更新成功率
        total = item.review_count
        item.success_rate = (item.success_rate * (total - 1) + 1.0) / total
        # 成功后降低难度
        item.difficulty = max(0.1, item.difficulty - 0.05)
        self._save()

    def review_fail(self, key: str):
        """标记复习失败"""
        if key not in self.memories:
            return
        item = self.memories[key]
        item.review_count += 1
        item.last_reviewed = datetime.now().isoformat()
        # 失败削弱记忆
        item.strength = max(0.1, item.strength - 0.1)
        # 更新成功率
        total = item.review_count
        item.success_rate = (item.success_rate * (total - 1)) / total
        # 失败后增加难度
        item.difficulty = min(1.0, item.difficulty + 0.1)
        self._save()

    def get_retention(self, key: str) -> float:
        """获取某条知识的当前记忆保持率"""
        if key not in self.memories:
            return 0.0
        item = self.memories[key]
        now = datetime.now()
        last = datetime.fromisoformat(item.last_reviewed)
        hours = (now - last).total_seconds() / 3600
        return self.curve.retention(hours, item.strength, item.review_count)

    def get_weak_memories(self, threshold: float = 0.5) -> List[MemoryItem]:
        """获取记忆薄弱的知识（保持率低于阈值）"""
        weak = []
        for key, item in self.memories.items():
            if self.get_retention(key) < threshold:
                weak.append(item)
        return weak

    def get_stats(self) -> Dict:
        """获取经验回放统计"""
        if not self.memories:
            return {"total": 0}

        items = list(self.memories.values())
        retentions = [self.get_retention(k) for k in self.memories.keys()]

        return {
            "total": len(items),
            "avg_strength": sum(i.strength for i in items) / len(items),
            "avg_retention": sum(retentions) / len(retentions),
            "avg_difficulty": sum(i.difficulty for i in items) / len(items),
            "weak_count": len([r for r in retentions if r < 0.5]),
            "total_reviews": sum(i.review_count for i in items)
        }


