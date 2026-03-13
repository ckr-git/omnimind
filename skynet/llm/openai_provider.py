"""OpenAI LLM 提供者"""

import os
import asyncio
from typing import List, Dict

try:
    import openai
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

from . import LLMProvider


class OpenAIProvider(LLMProvider):
    """OpenAI API 提供者"""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self._client = None

    def _get_client(self):
        if not HAS_OPENAI:
            raise ImportError("pip install openai")
        if not self._client:
            self._client = openai.OpenAI(api_key=self.api_key)
        return self._client

    def _sync_chat(self, messages: List[Dict], system: str = "") -> str:
        """同步调用"""
        client = self._get_client()
        msgs = []
        if system:
            msgs.append({"role": "system", "content": system})
        msgs.extend(messages)
        response = client.chat.completions.create(
            model="gpt-4",
            messages=msgs
        )
        return response.choices[0].message.content

    async def chat(self, messages: List[Dict], system: str = "") -> str:
        """异步调用"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, self._sync_chat, messages, system
        )
