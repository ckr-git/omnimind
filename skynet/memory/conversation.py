"""对话管理器 - 多轮对话上下文管理"""

from typing import List, Dict, Optional, Any
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Turn:
    """对话轮次"""
    user_input: str
    response: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    entities: List[str] = field(default_factory=list)
    intent: str = ""
    topic: str = ""


class ConversationManager:
    """多轮对话管理器"""

    def __init__(self, max_turns: int = 20):
        self.max_turns = max_turns
        self.turns: deque = deque(maxlen=max_turns)
        self.current_topic = None
        self.topic_history = []
        self.entity_memory = {}
        self.slot_values = {}

    def add_turn(self, user_input: str, response: str,
                 entities: List[str] = None, intent: str = "",
                 topic: str = ""):
        """添加对话轮次"""
        turn = Turn(
            user_input=user_input,
            response=response,
            entities=entities or [],
            intent=intent,
            topic=topic or self.current_topic or ""
        )
        self.turns.append(turn)

        # 更新话题
        if topic:
            self.current_topic = topic
            if topic not in self.topic_history:
                self.topic_history.append(topic)

        # 更新实体记忆
        for entity in (entities or []):
            self.entity_memory[entity] = len(self.turns) - 1

    def get_recent_turns(self, n: int = 5) -> List[Turn]:
        """获取最近n轮对话"""
        return list(self.turns)[-n:]

    def get_context_summary(self) -> str:
        """获取上下文摘要"""
        if not self.turns:
            return "No conversation yet."
        recent = self.get_recent_turns(3)
        lines = []
        for t in recent:
            lines.append(f"U: {t.user_input[:50]}")
            lines.append(f"A: {t.response[:50]}")
        return "\n".join(lines)

    def resolve_reference(self, text: str) -> str:
        """解析指代词"""
        pronouns = {"it", "this", "that", "they", "them"}
        words = text.lower().split()
        for i, word in enumerate(words):
            if word in pronouns and self.entity_memory:
                latest = max(self.entity_memory.items(), key=lambda x: x[1])
                words[i] = latest[0]
        return " ".join(words)

    def get_topic_context(self) -> Optional[str]:
        """获取当前话题上下文"""
        return self.current_topic

    def set_slot(self, name: str, value: Any):
        """设置槽位值"""
        self.slot_values[name] = value

    def get_slot(self, name: str) -> Optional[Any]:
        """获取槽位值"""
        return self.slot_values.get(name)

    def search_history(self, query: str) -> List[Turn]:
        """搜索对话历史"""
        results = []
        query_lower = query.lower()
        for turn in self.turns:
            if query_lower in turn.user_input.lower():
                results.append(turn)
            elif query_lower in turn.response.lower():
                results.append(turn)
        return results

    def get_entity_context(self, entity: str) -> Optional[Turn]:
        """获取实体相关的对话上下文"""
        if entity in self.entity_memory:
            idx = self.entity_memory[entity]
            if idx < len(self.turns):
                return list(self.turns)[idx]
        return None

    def clear(self):
        """清空对话历史"""
        self.turns.clear()
        self.current_topic = None
        self.topic_history.clear()
        self.entity_memory.clear()
        self.slot_values.clear()

    def detect_topic_change(self, text: str) -> bool:
        """检测话题是否改变"""
        if not self.turns:
            return True
        last = self.turns[-1]
        words_new = set(text.lower().split())
        words_old = set(last.user_input.lower().split())
        overlap = len(words_new & words_old)
        return overlap < 2

    def get_dialogue_state(self) -> Dict:
        """获取对话状态"""
        return {
            "turn_count": len(self.turns),
            "current_topic": self.current_topic,
            "entities": list(self.entity_memory.keys()),
            "slots": self.slot_values.copy()
        }

    def get_recent_topics(self, n: int = 3) -> List[str]:
        """获取最近n个话题"""
        return self.topic_history[-n:] if self.topic_history else []

    def is_topic_continuation(self, text: str) -> bool:
        """检测是否是话题延续"""
        if not self.current_topic:
            return False
        return self.current_topic.lower() in text.lower()

    def get_context_for_query(self, query: str) -> Dict:
        """获取查询相关的上下文"""
        return {
            "topic": self.current_topic,
            "recent_topics": self.get_recent_topics(),
            "entities": list(self.entity_memory.keys())[-5:],
            "turn_count": len(self.turns)
        }
