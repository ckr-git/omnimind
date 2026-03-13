"""事件系统"""

from typing import Callable, Dict, List
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Event:
    """事件对象"""
    name: str
    data: any
    source: str
    timestamp: datetime = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


class EventBus:
    """事件总线"""

    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = {}

    def subscribe(self, event_name: str, handler: Callable):
        """订阅事件"""
        if event_name not in self._handlers:
            self._handlers[event_name] = []
        self._handlers[event_name].append(handler)

    def unsubscribe(self, event_name: str, handler: Callable):
        """取消订阅"""
        if event_name in self._handlers:
            self._handlers[event_name].remove(handler)

    async def emit(self, event: Event):
        """发送事件"""
        handlers = self._handlers.get(event.name, [])
        for handler in handlers:
            await handler(event)
