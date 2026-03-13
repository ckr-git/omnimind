"""Claude LLM 提供者"""

import os
import asyncio
from typing import List, Dict

try:
    import anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False

from . import LLMProvider


class ClaudeProvider(LLMProvider):
    """Claude API 提供者"""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self._client = None

    def _get_client(self):
        if not HAS_ANTHROPIC:
            raise ImportError("pip install anthropic")
        if not self._client:
            self._client = anthropic.Anthropic(api_key=self.api_key)
        return self._client

    def _sync_chat(self, messages: List[Dict], system: str = "") -> str:
        """同步调用"""
        client = self._get_client()
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=system,
            messages=messages
        )
        return response.content[0].text

    async def chat(self, messages: List[Dict], system: str = "") -> str:
        """异步调用"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, self._sync_chat, messages, system
        )
