"""推理引擎 - 天网核心思维"""

from typing import List, Dict, Any, Optional
from .inference import InferenceEngine, KnowledgeValidator, CuriosityEngine
from .logic_engine import LogicEngine, NLReasoner, Term, Rule
from .rag import RAGEngine, RetrievalResult


class ReasoningEngine:
    """推理引擎 - 支持多层推理链"""

    def __init__(self):
        self.facts = {}
        self.rules = []
        self.conclusions = []
        self.chain = []
        self.depth = 0
        self.max_depth = 5
        self.trace = []  # 推理追踪

    def add_fact(self, key: str, value: Any):
        self.facts[key] = value
        self.trace.append(f"FACT: {key}={value}")

    def add_rule(self, condition: callable, action: callable):
        self.rules.append((condition, action))

    def reason(self) -> List[str]:
        self.conclusions = []
        self.chain = []
        self.depth = 0
        self.trace = []
        self.trace.append("REASON: start")
        return self._reason_recursive()

    def get_trace(self) -> List[str]:
        """获取推理追踪"""
        return self.trace.copy()

    def _reason_recursive(self) -> List[str]:
        """递归推理"""
        if self.depth >= self.max_depth:
            self.trace.append(f"MAX_DEPTH reached: {self.depth}")
            return self.conclusions
        self.depth += 1
        self.trace.append(f"DEPTH: {self.depth}")
        for cond, act in self.rules:
            if cond(self.facts):
                result = act(self.facts)
                if result not in self.conclusions:
                    self.conclusions.append(result)
                    self.chain.append(f"D{self.depth}: {result}")
                    self.trace.append(f"CONCLUDE: {result}")
        return self.conclusions

    def chain_reason(self, query: str, knowledge) -> str:
        """基于知识图谱的推理链"""
        steps = []
        current = query.lower().replace(" ", "_")

        # 查找直接知识
        node = knowledge.get_node(current)
        if node:
            steps.append(f"Found: {current}")

        # 查找关系链
        relations = knowledge.query(current)
        for src, rel, dst in relations[:3]:
            steps.append(f"{src} {rel} {dst}")

        return " -> ".join(steps) if steps else None

    def deep_reason(self, start: str, knowledge, depth: int = 3) -> List[str]:
        """深度推理 - 多层关系追踪"""
        visited = set()
        results = []
        self.trace.append(f"DEEP: {start} depth={depth}")
        self._explore(start, knowledge, depth, visited, results)
        return results

    def multi_path(self, start: str, end: str, knowledge, max_depth: int = 4) -> List[List[str]]:
        """多路径推理 - 找所有连接路径"""
        paths = []
        self._find_paths(start, end, knowledge, [], paths, max_depth)
        return paths

    def _find_paths(self, current: str, end: str, knowledge, path: list, paths: list, depth: int):
        """递归查找路径"""
        if depth <= 0:
            return
        if current == end:
            paths.append(path.copy())
            return
        rels = knowledge.query(current)
        for src, rel, dst in rels:
            next_node = dst if src == current else src
            if next_node not in path:
                path.append(f"{current}-{rel}->{next_node}")
                self._find_paths(next_node, end, knowledge, path, paths, depth - 1)
                path.pop()

    def _explore(self, node: str, knowledge, depth: int, visited: set, results: list):
        """递归探索知识图谱"""
        if depth <= 0 or node in visited:
            return
        visited.add(node)
        rels = knowledge.query(node)
        for src, rel, dst in rels:
            next_node = dst if src == node else src
            results.append(f"{src} -{rel}-> {dst}")
            self._explore(next_node, knowledge, depth - 1, visited, results)

    def confidence(self, subject: str, knowledge) -> float:
        """计算知识置信度"""
        node = knowledge.get_node(subject)
        rels = knowledge.query(subject)

        score = 0.0
        if node:
            score += 0.3
            if node.get("desc"):
                score += 0.2
        if rels:
            score += min(len(rels) * 0.1, 0.5)

        return round(score, 2)

    def hypothesize(self, observation: str, knowledge) -> List[str]:
        """假设生成 - 基于观察生成假设"""
        hypotheses = []
        words = observation.lower().split()
        for w in words:
            if len(w) > 3:
                rels = knowledge.query(w)
                for s, r, d in rels[:2]:
                    hypotheses.append(f"If {s}, then {r} {d}")
        return hypotheses[:5]

    def abductive_reason(self, effect: str, knowledge) -> List[str]:
        """溯因推理 - 从结果推原因"""
        causes = []
        rels = knowledge.query(effect.lower().replace(" ", "_"))
        for s, r, d in rels:
            if d == effect.lower().replace(" ", "_"):
                causes.append(f"{s} may cause {effect}")
        return causes[:3]

    def counterfactual(self, condition: str, knowledge) -> str:
        """反事实推理"""
        key = condition.lower().replace(" ", "_")
        rels = knowledge.query(key)
        if rels:
            s, r, d = rels[0]
            return f"If not {s}, then {d} might not exist"
        return f"Cannot reason about: {condition}"

    def chain_of_thought(self, question: str, knowledge) -> str:
        """思维链推理 - 逐步分析问题"""
        steps = []
        steps.append(f"Question: {question}")
        steps.append("Let me think step by step...")

        # 提取关键词
        words = [w for w in question.lower().split() if len(w) > 3]
        steps.append(f"Key concepts: {', '.join(words[:3])}")

        # 查找相关知识
        for w in words[:2]:
            node = knowledge.get_node(w)
            if node:
                steps.append(f"I know that {w}: {node.get('desc', '')[:80]}")

        # 推理结论
        steps.append("Based on this analysis...")
        return "\n".join(steps)
