"""经验回放系统测试"""

import pytest
import sys
import os
import tempfile
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from skynet.learning.experience_replay import (
    ExperienceReplay,
    MemoryItem,
    ForgettingCurve,
    ImportanceScorer,
    ReviewScheduler
)


class TestForgettingCurve:
    """遗忘曲线测试"""

    def test_initial_retention_is_one(self):
        """刚学习时保持率为1"""
        curve = ForgettingCurve()
        retention = curve.retention(0, strength=1.0, review_count=0)
        assert retention == 1.0

    def test_retention_decreases_over_time(self):
        """保持率随时间下降"""
        curve = ForgettingCurve()
        r1 = curve.retention(1, strength=1.0, review_count=0)
        r2 = curve.retention(24, strength=1.0, review_count=0)
        r3 = curve.retention(72, strength=1.0, review_count=0)

        assert r1 > r2 > r3
        assert r1 < 1.0
        assert r3 > 0.0

    def test_reviews_slow_forgetting(self):
        """复习次数越多遗忘越慢"""
        curve = ForgettingCurve()
        hours = 48

        r0 = curve.retention(hours, strength=1.0, review_count=0)
        r3 = curve.retention(hours, strength=1.0, review_count=3)
        r5 = curve.retention(hours, strength=1.0, review_count=5)

        assert r5 > r3 > r0

    def test_strength_affects_retention(self):
        """记忆强度影响保持率"""
        curve = ForgettingCurve()
        hours = 24

        r_weak = curve.retention(hours, strength=0.3, review_count=0)
        r_strong = curve.retention(hours, strength=1.0, review_count=0)

        assert r_strong > r_weak

    def test_optimal_review_time(self):
        """最佳复习时间计算"""
        curve = ForgettingCurve()
        hours = curve.optimal_review_time(strength=1.0, review_count=0)

        assert hours >= 1.0  # 至少1小时
        assert hours < 100  # 合理范围内


class TestImportanceScorer:
    """重要性评估器测试"""

    def test_base_score(self):
        """基础分数"""
        scorer = ImportanceScorer()
        score = scorer.score("random text")
        assert 0.0 <= score <= 1.0

    def test_keywords_increase_score(self):
        """关键词提高分数"""
        scorer = ImportanceScorer()

        s1 = scorer.score("random text")
        s2 = scorer.score("定义：这是一个重要概念")
        s3 = scorer.score("因为X所以Y导致Z")

        assert s2 > s1
        assert s3 > s1

    def test_access_count_bonus(self):
        """访问次数加分"""
        scorer = ImportanceScorer()

        s1 = scorer.score("test", access_count=0)
        s2 = scorer.score("test", access_count=5)

        assert s2 > s1


class TestExperienceReplay:
    """经验回放核心类测试"""

    def test_add_memory(self):
        """添加记忆"""
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            er = ExperienceReplay(f.name)

        key = er.add("猫是哺乳动物", category="生物")

        assert key is not None
        assert len(er.memories) == 1

        os.unlink(f.name)

    def test_duplicate_add_updates(self):
        """重复添加更新而非覆盖"""
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            er = ExperienceReplay(f.name)

        er.add("测试内容")
        er.add("测试内容")  # 重复添加

        assert len(er.memories) == 1
        item = list(er.memories.values())[0]
        assert item.review_count == 1  # 计数增加

        os.unlink(f.name)

    def test_review_success_strengthens(self):
        """复习成功增强记忆"""
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            er = ExperienceReplay(f.name)

        key = er.add("测试")
        initial_strength = er.memories[key].strength

        er.review_success(key)

        assert er.memories[key].strength > initial_strength
        os.unlink(f.name)

    def test_review_fail_weakens(self):
        """复习失败削弱记忆"""
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            er = ExperienceReplay(f.name)

        key = er.add("测试")
        initial_strength = er.memories[key].strength

        er.review_fail(key)

        assert er.memories[key].strength < initial_strength
        os.unlink(f.name)

    def test_get_review_batch(self):
        """获取复习批次"""
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            er = ExperienceReplay(f.name)

        er.add("知识1")
        er.add("知识2")
        er.add("知识3")

        batch = er.get_review_batch(2)

        assert len(batch) == 2
        os.unlink(f.name)

    def test_get_stats(self):
        """获取统计信息"""
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            er = ExperienceReplay(f.name)

        er.add("知识1")
        er.add("知识2")

        stats = er.get_stats()

        assert stats["total"] == 2
        assert "avg_strength" in stats
        assert "avg_retention" in stats
        os.unlink(f.name)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
