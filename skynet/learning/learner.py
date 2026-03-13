"""自主学习器 - 基于向量检索的语义学习"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import json

from ..memory.vector_store import VectorStore


@dataclass
class LearningRecord:
    """学习记录"""
    input_text: str
    output_text: str
    feedback: float = 0.0
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    category: str = ""


class SelfLearner:
    """自主学习器 - 基于向量检索的语义学习"""

    def __init__(self, storage_path: str = "./learning_data.json"):
        self.storage_path = storage_path
        self.records: List[LearningRecord] = []
        self.patterns: Dict[str, List[str]] = {}  # 保留兼容
        self.feedback_scores: Dict[str, float] = {}
        # 向量存储用于语义检索
        vector_path = storage_path.replace(".json", "_vectors.json")
        self.vector_store = VectorStore(vector_path)
        self._load()

    def _load(self):
        """加载学习数据"""
        try:
            with open(self.storage_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.patterns = data.get("patterns", {})
                self.feedback_scores = data.get("scores", {})
        except (FileNotFoundError, json.JSONDecodeError):
            pass

    def _save(self):
        """保存学习数据"""
        data = {"patterns": self.patterns, "scores": self.feedback_scores}
        with open(self.storage_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def learn(self, input_text: str, output_text: str, category: str = ""):
        """学习一次交互 - 使用向量存储"""
        record = LearningRecord(input_text, output_text, category=category)
        self.records.append(record)

        # 向量存储：存储输入-输出对
        doc_id = f"learn_{len(self.records)}_{datetime.now().strftime('%H%M%S')}"
        self.vector_store.add(
            content=input_text,
            metadata={"output": output_text, "category": category},
            doc_id=doc_id
        )

        # 保留旧模式兼容
        key = self._extract_key(input_text)
        if key not in self.patterns:
            self.patterns[key] = []
        self.patterns[key].append(output_text)
        self._save()

    def _extract_key(self, text: str) -> str:
        """提取关键词作为模式键"""
        words = text.lower().split()[:3]
        return "_".join(words) if words else "unknown"

    def feedback(self, input_text: str, score: float):
        """接收反馈"""
        key = self._extract_key(input_text)
        self.feedback_scores[key] = score
        self._save()

    def recall(self, input_text: str, threshold: float = 0.3) -> Optional[str]:
        """回忆相似输入的响应 - 使用向量语义检索"""
        # 优先使用向量检索
        results = self.vector_store.search(input_text, top_k=1)
        if results:
            doc, score = results[0]
            if score >= threshold:
                return doc.metadata.get("output")

        # 回退到旧模式
        key = self._extract_key(input_text)
        if key in self.patterns and self.patterns[key]:
            return self.patterns[key][-1]
        return None

    def semantic_recall(self, query: str, top_k: int = 3) -> List[Tuple[str, str, float]]:
        """语义回忆 - 返回多个相似结果"""
        results = self.vector_store.search(query, top_k)
        output = []
        for doc, score in results:
            input_text = doc.content
            output_text = doc.metadata.get("output", "")
            output.append((input_text, output_text, score))
        return output

    def get_stats(self) -> Dict:
        """获取学习统计"""
        return {
            "patterns": len(self.patterns),
            "records": len(self.records),
            "vectors": self.vector_store.count(),
            "avg_score": sum(self.feedback_scores.values()) / max(len(self.feedback_scores), 1)
        }

    def find_similar(self, text: str, top_k: int = 5) -> List[str]:
        """查找相似模式 - 使用向量检索"""
        results = self.vector_store.search(text, top_k)
        similar = []
        for doc, score in results:
            if score > 0.1:
                similar.append(doc.content)
        return similar

    def improve(self, input_text: str, better_output: str):
        """改进响应"""
        key = self._extract_key(input_text)
        if key in self.patterns:
            self.patterns[key] = [better_output]
        else:
            self.patterns[key] = [better_output]
        self._save()

    def generalize(self) -> Dict[str, str]:
        """泛化学习 - 从模式中提取规则"""
        rules = {}
        for key, outputs in self.patterns.items():
            if len(outputs) >= 2:
                rules[key] = outputs[-1]
        return rules
