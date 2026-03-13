"""向量存储 - 基于余弦相似度的语义检索"""

import json
import math
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Union, Any
from dataclasses import dataclass, field
from datetime import datetime


def _get_embedder(backend: str, **kwargs):
    """延迟导入嵌入器，避免循环导入"""
    from ..core.embeddings import get_embedder
    return get_embedder(backend, **kwargs)


def _cosine_similarity(v1: List[float], v2: List[float]) -> float:
    """余弦相似度"""
    dot = sum(a * b for a, b in zip(v1, v2))
    norm1 = math.sqrt(sum(a * a for a in v1))
    norm2 = math.sqrt(sum(b * b for b in v2))
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)


def _is_fallback_embedder(embedder) -> bool:
    """检查是否为 FallbackEmbedding"""
    return type(embedder).__name__ == 'FallbackEmbedding'


@dataclass
class Document:
    """文档记录"""
    id: str
    content: str
    embedding: List[float]
    metadata: Dict = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class VectorStore:
    """向量存储 - 支持语义检索，使用统一嵌入器"""

    def __init__(
        self,
        storage_path: str = "./vector_store.json",
        embedder: Union[Any, str] = "auto",
        **embedder_kwargs
    ):
        """
        Args:
            storage_path: 存储路径
            embedder: 嵌入器实例或类型 ("auto", "sentence-transformers", "ollama", "fallback")
        """
        self.storage_path = Path(storage_path)

        # 初始化嵌入器
        if isinstance(embedder, str):
            self.embedder = _get_embedder(embedder, **embedder_kwargs)
        else:
            self.embedder = embedder

        self.documents: Dict[str, Document] = {}
        self._load()

    @property
    def dim(self) -> int:
        return self.embedder.dim

    def _load(self):
        """加载存储"""
        if not self.storage_path.exists():
            return

        try:
            with open(self.storage_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            for doc_data in data.get("documents", []):
                emb = doc_data.get("embedding", [])
                # 维度不匹配时重新嵌入
                if len(emb) != self.dim:
                    emb = self.embedder.embed(doc_data["content"])

                doc = Document(
                    id=doc_data["id"],
                    content=doc_data["content"],
                    embedding=emb,
                    metadata=doc_data.get("metadata", {}),
                    timestamp=doc_data.get("timestamp", "")
                )
                self.documents[doc.id] = doc

            # 恢复 FallbackEmbedding 的 IDF
            if _is_fallback_embedder(self.embedder):
                self.embedder.idf = data.get("idf", {})
                self.embedder.doc_count = data.get("doc_count", 0)

        except (json.JSONDecodeError, KeyError):
            pass

    def _save(self):
        """保存存储"""
        data = {
            "documents": [
                {
                    "id": doc.id,
                    "content": doc.content,
                    "embedding": doc.embedding,
                    "metadata": doc.metadata,
                    "timestamp": doc.timestamp
                }
                for doc in self.documents.values()
            ],
            "embedder_dim": self.dim
        }

        # 保存 FallbackEmbedding 的 IDF
        if _is_fallback_embedder(self.embedder):
            data["idf"] = self.embedder.idf
            data["doc_count"] = self.embedder.doc_count

        with open(self.storage_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add(self, content: str, metadata: Dict = None, doc_id: str = None) -> str:
        """添加文档"""
        if doc_id is None:
            doc_id = f"doc_{len(self.documents)}_{datetime.now().strftime('%Y%m%d%H%M%S')}"

        embedding = self.embedder.embed(content)
        doc = Document(
            id=doc_id,
            content=content,
            embedding=embedding,
            metadata=metadata or {}
        )
        self.documents[doc_id] = doc

        # 更新 FallbackEmbedding 的 IDF
        if _is_fallback_embedder(self.embedder):
            all_contents = [d.content for d in self.documents.values()]
            self.embedder.update_idf(all_contents)

        self._save()
        return doc_id

    def add_batch(self, contents: List[str], metadatas: List[Dict] = None) -> List[str]:
        """批量添加文档"""
        if metadatas is None:
            metadatas = [{}] * len(contents)

        embeddings = self.embedder.embed_batch(contents)
        doc_ids = []

        for i, (content, embedding, metadata) in enumerate(zip(contents, embeddings, metadatas)):
            doc_id = f"doc_{len(self.documents)}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{i}"
            doc = Document(
                id=doc_id,
                content=content,
                embedding=embedding,
                metadata=metadata
            )
            self.documents[doc_id] = doc
            doc_ids.append(doc_id)

        if _is_fallback_embedder(self.embedder):
            all_contents = [d.content for d in self.documents.values()]
            self.embedder.update_idf(all_contents)

        self._save()
        return doc_ids

    def search(self, query: str, top_k: int = 5, threshold: float = 0.0) -> List[Tuple[Document, float]]:
        """语义搜索

        Args:
            query: 查询文本
            top_k: 返回数量
            threshold: 相似度阈值
        """
        if not self.documents:
            return []

        query_embedding = self.embedder.embed(query)
        results = []

        for doc in self.documents.values():
            sim = _cosine_similarity(query_embedding, doc.embedding)
            if sim >= threshold:
                results.append((doc, sim))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

    def get(self, doc_id: str) -> Optional[Document]:
        """获取文档"""
        return self.documents.get(doc_id)

    def delete(self, doc_id: str) -> bool:
        """删除文档"""
        if doc_id in self.documents:
            del self.documents[doc_id]
            self._save()
            return True
        return False

    def clear(self):
        """清空所有文档"""
        self.documents.clear()
        if _is_fallback_embedder(self.embedder):
            self.embedder.idf.clear()
            self.embedder.doc_count = 0
        self._save()

    def count(self) -> int:
        """文档数量"""
        return len(self.documents)

    def reindex(self):
        """重新索引所有文档（更换嵌入器后使用）"""
        contents = [doc.content for doc in self.documents.values()]
        embeddings = self.embedder.embed_batch(contents)

        for doc, emb in zip(self.documents.values(), embeddings):
            doc.embedding = emb

        self._save()
