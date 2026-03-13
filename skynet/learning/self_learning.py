"""自主学习循环 - 让 Omnimind 自己学习"""

from skynet.core.mind import Omnimind
from skynet.knowledge.base_knowledge import (
    MATH_KNOWLEDGE, PHYSICS_KNOWLEDGE, LOGIC_KNOWLEDGE,
    LANGUAGE_KNOWLEDGE, COMMON_SENSE, get_causal_pairs,
    TAXONOMY_KNOWLEDGE, WORLD_MODEL, COMMONSENSE_REASONING
)

class SelfLearningLoop:
    """自主学习循环"""

    def __init__(self, mind: Omnimind):
        self.mind = mind
        self.learning_history = []
        self.questions_explored = []

    def bootstrap(self):
        """初始化基础知识"""
        print("[Bootstrap] Loading base knowledge...")
        count = 0
        for f in MATH_KNOWLEDGE + PHYSICS_KNOWLEDGE:
            self.mind.learn(f, 1.0)
            count += 1
        for f in LOGIC_KNOWLEDGE + LANGUAGE_KNOWLEDGE:
            self.mind.learn(f, 1.0)
            count += 1
        for f in COMMON_SENSE:
            self.mind.learn(f, 1.0)
            count += 1
        for f in TAXONOMY_KNOWLEDGE:
            self.mind.learn(f, 1.0)
            count += 1
        for f in WORLD_MODEL:
            self.mind.learn(f, 1.0)
            count += 1
        for f in COMMONSENSE_REASONING:
            self.mind.learn(f, 1.0)
            count += 1
        for c, e, s in get_causal_pairs():
            self.mind.causal.add_cause_effect(c, e, s)
        print(f"[Bootstrap] Loaded {count} facts")
        return count

    def explore_topic(self, topic: str):
        """探索一个主题"""
        print(f"\n[Explore] Topic: {topic}")

        # 生成问题
        questions = self.mind.ask_question(topic)
        if not questions:
            print("  No questions to explore")
            return

        for q in questions[:2]:
            print(f"  Q: {q}")
            self.questions_explored.append(q)

            # 尝试回答
            answer = self.mind.think(q)
            print(f"  A: {answer[:60]}...")

    def learn_cycle(self, cycles: int = 3):
        """执行学习循环"""
        print(f"\n[Learning] Starting {cycles} cycles...")

        for i in range(cycles):
            print(f"\n--- Cycle {i+1} ---")

            # 1. 知识推导
            derived = self.mind.derive_new_knowledge()
            if derived:
                print(f"  Derived {len(derived)} new facts")

            # 2. 找知识空白
            gaps = self.mind.find_knowledge_gaps()
            if gaps:
                print(f"  Found {len(gaps)} gaps")
                topic = gaps[0].split()[-1].rstrip("?")
                self.explore_topic(topic)
            else:
                topics = ["energy", "time", "space"]
                if i < len(topics):
                    self.explore_topic(topics[i])

    def test_knowledge(self):
        """测试学习效果"""
        print("\n[Test] Knowledge check...")

        tests = [
            ("What is one plus one?", ["two", "2"]),
            ("How many hours in a day?", ["24"]),
            ("What do humans need to breathe?", ["air"]),
        ]

        passed = 0
        for q, keywords in tests:
            r = self.mind.think(q)
            found = any(k in r.lower() for k in keywords)
            status = "PASS" if found else "FAIL"
            if found:
                passed += 1
            print(f"  [{status}] {q}")

        print(f"  Score: {passed}/{len(tests)}")
        return passed

    def run(self):
        """运行完整学习流程"""
        print("=" * 50)
        print("SELF-LEARNING LOOP")
        print("=" * 50)

        # 1. 初始化
        self.bootstrap()

        # 2. 学习循环
        self.learn_cycle(3)

        # 3. 测试
        score = self.test_knowledge()

        print("\n" + "=" * 50)
        print(f"Learning complete!")
        print(f"  Memories: {len(self.mind.memory.memories)}")
        print(f"  Questions explored: {len(self.questions_explored)}")
        print("=" * 50)

    def autonomous_learn_cycle(self, max_cycles: int = 5):
        """自主学习循环 - 整合提问、泛化、矛盾检测"""
        print("\n[Autonomous Learning] Starting...")

        for cycle in range(max_cycles):
            print(f"\n--- Autonomous Cycle {cycle + 1} ---")

            # 1. 生成好奇心问题
            questions = self._generate_curiosity_questions()
            if questions:
                print(f"  Generated {len(questions)} questions")
                for q in questions[:2]:
                    print(f"    - {q.get('question', '')}")

            # 2. 知识泛化
            generalizations = self._generalize_knowledge()
            if generalizations:
                print(f"  Generalized {len(generalizations)} rules")
                for g in generalizations[:2]:
                    print(f"    - {g.get('rule', '')}")
                    # 学习泛化规则
                    self.mind.learn(g['rule'], g.get('confidence', 0.8))

            # 3. 矛盾检测
            contradictions = self._detect_contradictions()
            if contradictions:
                print(f"  Found {len(contradictions)} contradictions")
                for c in contradictions[:2]:
                    print(f"    - {c.get('explanation', '')}")

            # 4. 如果没有新发现，停止
            if not questions and not generalizations:
                print("  No new discoveries, stopping")
                break

        print("\n[Autonomous Learning] Complete")

    def _generate_curiosity_questions(self):
        """生成好奇心问题"""
        if hasattr(self.mind, '_inference'):
            if self.mind._inference is None:
                from ..reasoning.inference import InferenceEngine
                self.mind._inference = InferenceEngine(self.mind)
            return self.mind._inference.generate_questions()
        return []

    def _generalize_knowledge(self):
        """知识泛化"""
        if hasattr(self.mind, '_inference'):
            if self.mind._inference is None:
                from ..reasoning.inference import InferenceEngine
                self.mind._inference = InferenceEngine(self.mind)
            return self.mind._inference.generalize_knowledge()
        return []

    def _detect_contradictions(self):
        """矛盾检测"""
        if hasattr(self.mind, '_inference'):
            if self.mind._inference is None:
                from ..reasoning.inference import InferenceEngine
                self.mind._inference = InferenceEngine(self.mind)
            return self.mind._inference.detect_contradictions()
        return []

        return score
