"""记忆基类"""

from abc import ABC, abstractmethod
from typing import Any, List, Optional


class BaseMemory(ABC):
    """记忆系统基类"""

    @abstractmethod
    def store(self, key: str, value: Any):
        """存储记忆"""
        pass

    @abstractmethod
    def retrieve(self, key: str) -> Optional[Any]:
        """检索记忆"""
        pass

    @abstractmethod
    def search(self, query: str) -> List[Any]:
        """搜索相关记忆"""
        pass

    @abstractmethod
    def clear(self):
        """清空记忆"""
        pass
