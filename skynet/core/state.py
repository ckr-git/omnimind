"""状态机"""

from typing import Dict, Optional, Callable
from enum import Enum


class State(Enum):
    IDLE = "idle"
    THINKING = "thinking"
    ACTING = "acting"
    WAITING = "waiting"
    ERROR = "error"


class StateMachine:
    """状态机"""

    def __init__(self):
        self._state = State.IDLE
        self._transitions: Dict[tuple, State] = {}
        self._on_enter: Dict[State, Callable] = {}

    @property
    def state(self) -> State:
        return self._state

    def add_transition(self, from_state: State, to_state: State):
        """添加状态转换"""
        self._transitions[(from_state, to_state)] = to_state

    def on_enter(self, state: State, callback: Callable):
        """设置进入状态回调"""
        self._on_enter[state] = callback

    def transition(self, to_state: State) -> bool:
        """执行状态转换"""
        key = (self._state, to_state)
        if key in self._transitions:
            self._state = to_state
            if to_state in self._on_enter:
                self._on_enter[to_state]()
            return True
        return False
