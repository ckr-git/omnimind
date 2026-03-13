"""Ollama 本地LLM提供者"""

import json
import asyncio
from typing import List, Dict
from urllib.request import urlopen, Request

from . import LLMProvider


class OllamaProvider(LLMProvider):
    """Ollama 本地模型"""

    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.model = "llama3"

    def _sync_chat(self, messages: List[Dict], system: str = "") -> str:
        """同步调用（内部使用）"""
        url = f"{self.base_url}/api/chat"
        data = {
            "model": self.model,
            "messages": messages,
            "stream": False
        }
        if system:
            data["system"] = system

        req = Request(url, json.dumps(data).encode(),
                     headers={"Content-Type": "application/json"})
        with urlopen(req, timeout=60) as resp:
            result = json.loads(resp.read())
            return result["message"]["content"]

    async def chat(self, messages: List[Dict], system: str = "") -> str:
        """异步调用 - 在线程池中执行同步请求"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, self._sync_chat, messages, system
        )
