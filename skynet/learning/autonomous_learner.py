"""自主学习系统 - 让 Omnimind 真正学习基础知识"""

from skynet.core.mind import Omnimind
from skynet.knowledge.base_knowledge import (
    get_all_knowledge,
    get_causal_pairs,
    get_analogies,
    get_kg_triples
)

class AutonomousLearner:
    """自主学习器"""

    def __init__(self, mind: Omnimind):
        self.mind = mind
        self.learned_count = 0
        self.learning_log = []

    def learn_facts(self, facts: list, category: str = "general"):
        """学习事实知识"""
        print(f"\n[Learning] {category}: {len(facts)} facts")
        for fact in facts:
            self.mind.learn(fact, importance=1.0)
            self.learned_count += 1
            self.learning_log.append({
                "type": "fact",
                "category": category,
                "content": fact
            })
        print(f"  Learned {len(facts)} facts")

    def learn_causal(self, pairs: list):
        """学习因果关系"""
        print(f"\n[Learning] Causal relations: {len(pairs)} pairs")
        for cause, effect, strength in pairs:
            self.mind.causal.add_cause_effect(cause, effect, strength)
            self.learning_log.append({
                "type": "causal",
                "cause": cause,
                "effect": effect,
                "strength": strength
            })
        print(f"  Learned {len(pairs)} causal relations")

    def learn_analogies(self, analogies: list):
        """学习类比关系"""
        print(f"\n[Learning] Analogies: {len(analogies)} sets")
        for a, b, c, d in analogies:
            self.mind.analogical.store_analogy(a, b, c, d)
            # 同时学习关系
            self.mind.reason.learn_relation(a, b, f"{a}_to_{b}")
            self.learning_log.append({
                "type": "analogy",
                "relation": f"{a}:{b}::{c}:{d}"
            })
        print(f"  Learned {len(analogies)} analogies")

    def learn_kg(self, triples: list):
        """学习知识图谱"""
        print(f"\n[Learning] Knowledge graph: {len(triples)} triples")
        for subj, rel, obj in triples:
            self.mind.kg.add_relation(subj, rel, obj)
            self.learning_log.append({
                "type": "kg_triple",
                "triple": (subj, rel, obj)
            })
        print(f"  Learned {len(triples)} triples")

    def get_stats(self):
        """获取学习统计"""
        return {
            "total_learned": self.learned_count,
            "memories": len(self.mind.memory.memories),
            "causal_links": len(self.mind.causal.causal_links),
            "analogies": len(self.mind.analogical.analogies),
            "kg_relations": len(self.mind.kg.relations),
            "word_vectors": len(self.mind.semantic.word_vectors)
        }
