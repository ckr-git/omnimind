"""RAG (Retrieval-Augmented Generation) 模块

整合检索与生成:
1. 语义检索相关知识
2. 符号推理验证
3. 模板/规则生成回退
"""

from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

from ..core.embeddings import get_embedder, cosine_similarity, EmbeddingProvider
from ..memory.vector_store import VectorStore
from .logic_engine import LogicEngine, NLReasoner


@dataclass
class RetrievalResult:
    """检索结果"""
    content: str
    score: float
    source: str  # "memory", "knowledge", "logic"
    metadata: Dict = None


class RAGEngine:
    """RAG 引擎 - 检索增强生成"""

    def __init__(
        self,
        embedder: EmbeddingProvider = None,
        knowledge_path: str = "./rag_knowledge.json"
    ):
        # 嵌入器
        self.embedder = embedder or get_embedder("auto")

        # 知识库
        self.knowledge_store = VectorStore(
            storage_path=knowledge_path,
            embedder=self.embedder
        )

        # 符号推理引擎
        self.logic = LogicEngine()
        self.nl_reasoner = NLReasoner()

        # 生成模板
        self.templates = self._init_templates()

    def _init_templates(self) -> Dict[str, str]:
        """初始化响应模板"""
        return {
            "definition": "关于{topic}：{content}",
            "explanation": "{content}。这是因为{reason}。",
            "list": "{topic}包括：{items}",
            "comparison": "{a}和{b}的区别：{diff}",
            "unknown": "关于{topic}，我目前了解有限。{fallback}",
            "logic_result": "根据推理：{premises} => {conclusion}",
        }

    def add_knowledge(self, content: str, metadata: Dict = None) -> str:
        """添加知识"""
        return self.knowledge_store.add(content, metadata)

    def add_knowledge_batch(self, contents: List[str]) -> List[str]:
        """批量添加知识"""
        return self.knowledge_store.add_batch(contents)

    def add_rule(self, statement: str) -> str:
        """添加逻辑规则（自然语言）"""
        return self.nl_reasoner.tell(statement)

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        threshold: float = 0.3
    ) -> List[RetrievalResult]:
        """检索相关知识"""
        results = []

        # 1. 向量检索
        vector_results = self.knowledge_store.search(query, top_k, threshold)
        for doc, score in vector_results:
            results.append(RetrievalResult(
                content=doc.content,
                score=score,
                source="knowledge",
                metadata=doc.metadata
            ))

        # 2. 排序
        results.sort(key=lambda x: x.score, reverse=True)
        return results[:top_k]

    def reason(self, query: str) -> Optional[str]:
        """符号推理"""
        # 尝试解析为逻辑查询
        parsed = self.nl_reasoner.parser.parse(query)
        if parsed and parsed[0] == "query":
            _, predicate, entity = parsed
            self.logic.forward_chain()
            if self.logic.query(predicate, entity):
                return f"是的，{entity} 是 {predicate}"

        return None

    def generate(
        self,
        query: str,
        context: List[RetrievalResult],
        intent: str = "question"
    ) -> str:
        """生成响应"""
        # 1. 尝试符号推理
        logic_result = self.reason(query)
        if logic_result:
            return logic_result

        # 2. 基于检索结果生成
        if context:
            best = context[0]
            if best.score > 0.5:
                return self._format_response(query, best.content, intent)

        # 3. 规则回退
        return self._fallback_response(query, context)

    def _format_response(
        self,
        query: str,
        content: str,
        intent: str
    ) -> str:
        """格式化响应"""
        topic = self._extract_topic(query)

        if "什么" in query or "what" in query.lower():
            template = self.templates["definition"]
            return template.format(topic=topic, content=content)

        if "为什么" in query or "why" in query.lower():
            template = self.templates["explanation"]
            return template.format(content=content, reason="基于已知知识")

        return content

    def _extract_topic(self, query: str) -> str:
        """提取话题"""
        stopwords = {
            "什么", "是", "的", "吗", "呢", "啊",
            "what", "is", "are", "the", "a", "an"
        }
        words = query.replace("?", "").replace("？", "").split()
        topics = [w for w in words if w.lower() not in stopwords]
        return topics[0] if topics else query

    def _fallback_response(
        self,
        query: str,
        context: List[RetrievalResult]
    ) -> str:
        """回退响应"""
        topic = self._extract_topic(query)

        if context:
            hints = [r.content[:50] for r in context[:2]]
            fallback = f"相关信息：{'; '.join(hints)}"
        else:
            fallback = "你可以告诉我更多相关信息。"

        return self.templates["unknown"].format(
            topic=topic,
            fallback=fallback
        )

    def query(self, query: str, top_k: int = 5) -> str:
        """完整 RAG 查询流程"""
        # 1. 检索
        context = self.retrieve(query, top_k)

        # 2. 生成
        response = self.generate(query, context)

        return response
