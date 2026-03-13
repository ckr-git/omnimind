"""对话生成器 - 生成自然流畅的回复"""

from typing import List, Dict, Optional
import random


class ResponseGenerator:
    """回复生成器 - 增强版"""

    def __init__(self):
        self.templates = {}
        self.context_memory = []
        self.style = "friendly"
        self._init_templates()

    def _init_templates(self):
        """初始化回复模板"""
        self.templates = {
            "greet": [
                "Hello! How can I help you today?",
                "Hi there! What would you like to know?",
                "Hey! I'm here to assist you."
            ],
            "ask": [
                "{answer}",
                "Here's what I found: {answer}",
                "Based on my knowledge: {answer}"
            ],
            "explain": [
                "{content}",
                "Let me explain: {content}",
                "Here's the explanation: {content}"
            ],
            "learn": [
                "Got it! I've learned that {topic}.",
                "Understood. I'll remember that {topic}.",
                "Learned: {topic}"
            ],
            "error": [
                "I'm not sure about that. Could you rephrase?",
                "I don't have information on that yet.",
                "Could you provide more details?"
            ],
            "confirm": [
                "Done!",
                "Completed successfully.",
                "All set!"
            ]
        }

    def generate(self, intent: str, context: Dict = None) -> str:
        """生成回复"""
        templates = self.templates.get(intent, self.templates.get("error", [""]))
        template = random.choice(templates)

        if context:
            try:
                return template.format(**context)
            except KeyError:
                return template
        return template

    def add_context(self, key: str, value: str):
        """添加上下文"""
        self.context_memory.append({key: value})
        if len(self.context_memory) > 10:
            self.context_memory.pop(0)

    def add_template(self, intent: str, template: str):
        """添加模板"""
        if intent not in self.templates:
            self.templates[intent] = []
        self.templates[intent].append(template)

    def compose(self, parts: List[str]) -> str:
        """组合多个部分成完整回复"""
        return " ".join(p for p in parts if p)

    def set_style(self, style: str):
        """设置回复风格"""
        self.style = style

    def humanize(self, text: str) -> str:
        """使回复更人性化"""
        # 添加适当的连接词
        connectors = ["Also, ", "Additionally, ", "Furthermore, "]
        if len(text) > 100 and ". " in text:
            parts = text.split(". ", 1)
            if len(parts) == 2:
                return f"{parts[0]}. {random.choice(connectors)}{parts[1]}"
        return text
