"""短期记忆 - 基于队列的有限容量记忆"""

from typing import Any, List, Optional
from collections import deque
from .base import BaseMemory


class ShortTermMemory(BaseMemory):
    """短期记忆，有容量限制"""

    def __init__(self, capacity: int = 100):
        self.capacity = capacity
        self._storage: deque = deque(maxlen=capacity)
        self._index: dict = {}

    def store(self, key: str, value: Any):
        self._storage.append((key, value))
        self._index[key] = value

    def retrieve(self, key: str) -> Optional[Any]:
        return self._index.get(key)

    def search(self, query: str) -> List[Any]:
        results = []
        for k, v in self._storage:
            if query.lower() in str(k).lower():
                results.append(v)
        return results

    def clear(self):
        self._storage.clear()
        self._index.clear()
