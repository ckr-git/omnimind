"""对话流生成器 - 生成连贯自然的对话"""

from typing import List, Dict, Optional


class DialogueFlow:
    """对话流生成器"""

    def __init__(self):
        self.context = []
        self.style = "friendly"

    def add_context(self, text: str):
        """添加上下文"""
        self.context.append(text)
        if len(self.context) > 10:
            self.context.pop(0)

    def generate(self, content: str, intent: str) -> str:
        """生成回复"""
        prefix = self._get_prefix(intent)
        return f"{prefix}{content}"

    def _get_prefix(self, intent: str) -> str:
        """获取回复前缀"""
        prefixes = {
            "greet": "",
            "ask": "",
            "explain": "Let me explain: ",
            "help": "I can help with that. "
        }
        return prefixes.get(intent, "")

    def set_style(self, style: str):
        """设置对话风格"""
        self.style = style
