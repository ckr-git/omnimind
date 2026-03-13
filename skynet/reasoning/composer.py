"""智能回复组合器"""

from typing import Dict, List, Optional


class SmartComposer:
    """智能回复组合"""

    def __init__(self):
        self.connectors = ["Also,", "Moreover,", "In addition,"]

    def compose(self, parts: List[str]) -> str:
        """组合多个部分"""
        if not parts:
            return ""
        if len(parts) == 1:
            return parts[0]
        return " ".join(parts)

    def smart_compose(self, knowledge: str, reasoning: str) -> str:
        """智能组合知识和推理"""
        if knowledge and reasoning:
            return f"{knowledge} {reasoning}"
        return knowledge or reasoning or ""

    def format_response(self, content: str) -> str:
        """格式化回复"""
        if not content:
            return ""
        content = content.strip()
        if not content.endswith(('.', '!', '?')):
            content += '.'
        return content
