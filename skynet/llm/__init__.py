"""LLM 提供者接口"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any


class LLMProvider(ABC):
    """LLM提供者基类"""

    @abstractmethod
    async def chat(self, messages: List[Dict], system: str = "") -> str:
        pass


from .claude import ClaudeProvider
from .openai_provider import OpenAIProvider
from .ollama import OllamaProvider
from .local import LocalEngine, OmnimindBrain

__all__ = [
    "LLMProvider",
    "ClaudeProvider",
    "OpenAIProvider",
    "OllamaProvider",
    "LocalEngine",
    "OmnimindBrain"
]
