"""长期记忆 - 持久化存储 + 向量检索"""

import json
from pathlib import Path
from typing import Any, List, Optional, Tuple
from .base import BaseMemory
from .vector_store import VectorStore, Document


class LongTermMemory(BaseMemory):
    """长期记忆，支持持久化和语义检索"""

    def __init__(self, storage_path: str = "./memory.json"):
        self.storage_path = Path(storage_path)
        self._storage: dict = {}
        # 向量存储用于语义检索
        vector_path = str(self.storage_path).replace(".json", "_vectors.json")
        self.vector_store = VectorStore(vector_path)
        self._load()

    def _load(self):
        if self.storage_path.exists():
            with open(self.storage_path, "r", encoding="utf-8") as f:
                self._storage = json.load(f)

    def _save(self):
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(self._storage, f, ensure_ascii=False, indent=2)

    def store(self, key: str, value: Any):
        """存储键值对，同时添加到向量库"""
        self._storage[key] = value
        # 将内容添加到向量存储
        content = f"{key}: {value}" if isinstance(value, str) else f"{key}: {json.dumps(value)}"
        self.vector_store.add(content, metadata={"key": key}, doc_id=key)
        self._save()

    def retrieve(self, key: str) -> Optional[Any]:
        return self._storage.get(key)

    def search(self, query: str) -> List[Any]:
        """关键词搜索"""
        results = []
        for k, v in self._storage.items():
            if query.lower() in k.lower():
                results.append(v)
        return results

    def semantic_search(self, query: str, top_k: int = 5) -> List[Tuple[str, Any, float]]:
        """语义搜索 - 基于向量相似度"""
        results = self.vector_store.search(query, top_k)
        output = []
        for doc, score in results:
            key = doc.metadata.get("key", doc.id)
            value = self._storage.get(key)
            if value is not None:
                output.append((key, value, score))
        return output

    def clear(self):
        self._storage.clear()
        self.vector_store.clear()
        self._save()
