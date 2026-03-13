"""AGI控制器 - 统一智能系统"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
from datetime import datetime


class AGIState(Enum):
    """AGI状态"""
    IDLE = "idle"
    THINKING = "thinking"
    ACTING = "acting"
    LEARNING = "learning"
    PLANNING = "planning"
    REFLECTING = "reflecting"


@dataclass
class Goal:
    """目标结构"""
    name: str
    priority: int = 5
    deadline: Optional[datetime] = None
    progress: float = 0.0
    sub_goals: List[str] = None

    def __post_init__(self):
        if self.sub_goals is None:
            self.sub_goals = []


class AGIController:
    """AGI控制器 - BDI架构增强版"""

    def __init__(self):
        self.state = AGIState.IDLE
        self.goals: List[Goal] = []
        self.beliefs: Dict[str, Any] = {}
        self.desires: List[str] = []
        self.intentions: List[str] = []
        self.memory: List[Dict] = []
        self.world_model: Dict[str, Any] = {}

    def add_goal(self, name: str, priority: int = 5):
        """添加目标"""
        goal = Goal(name=name, priority=priority)
        self.goals.append(goal)
        self._sort_goals()

    def _sort_goals(self):
        """按优先级排序目标"""
        self.goals.sort(key=lambda g: g.priority, reverse=True)

    def update_belief(self, key: str, value: Any):
        """更新信念"""
        self.beliefs[key] = value
        self.world_model[key] = value

    def think(self, input_text: str) -> Dict:
        """思考 - 深度推理"""
        self.state = AGIState.THINKING

        # 分析输入
        analysis = {
            "input": input_text,
            "relevant_beliefs": self._find_relevant_beliefs(input_text),
            "active_goals": [g.name for g in self.goals[:3]],
            "suggested_action": self._suggest_action(input_text)
        }

        self.memory.append({"type": "thought", "data": analysis})
        self.state = AGIState.IDLE
        return analysis

    def _find_relevant_beliefs(self, text: str) -> List[str]:
        """查找相关信念"""
        relevant = []
        words = text.lower().split()
        for key in self.beliefs:
            if any(w in key.lower() for w in words):
                relevant.append(key)
        return relevant[:5]

    def _suggest_action(self, text: str) -> str:
        """建议行动"""
        if "?" in text:
            return "answer"
        if any(w in text.lower() for w in ["create", "make", "build"]):
            return "create"
        if any(w in text.lower() for w in ["learn", "remember"]):
            return "learn"
        return "respond"

    def act(self, action: str) -> Dict:
        """执行行动"""
        self.state = AGIState.ACTING
        self.intentions.append(action)

        result = {
            "action": action,
            "success": True,
            "state": self.state.value
        }

        self.memory.append({"type": "action", "data": result})
        self.state = AGIState.IDLE
        return result

    def learn(self, experience: str):
        """学习 - 从经验中提取知识"""
        self.state = AGIState.LEARNING

        # 提取关键词作为新信念
        words = experience.lower().split()
        for word in words:
            if len(word) > 3:
                self.beliefs[f"learned_{word}"] = True

        self.memory.append({"type": "learning", "data": experience})
        self.state = AGIState.IDLE

    def get_status(self) -> Dict:
        """获取状态"""
        return {
            "state": self.state.value,
            "goals": len(self.goals),
            "beliefs": len(self.beliefs),
            "memory_size": len(self.memory),
            "intentions": len(self.intentions)
        }

    def select_goal(self) -> Optional[Goal]:
        """选择当前目标"""
        return self.goals[0] if self.goals else None

    def complete_goal(self, goal_name: str):
        """完成目标"""
        self.goals = [g for g in self.goals if g.name != goal_name]

    def plan(self, goal: Goal) -> List[str]:
        """为目标生成计划"""
        steps = [
            f"Analyze: {goal.name}",
            f"Prepare: {goal.name}",
            f"Execute: {goal.name}",
            f"Verify: {goal.name}"
        ]
        return steps

    def pursue_goal(self) -> Optional[str]:
        """追求当前目标"""
        goal = self.select_goal()
        if not goal:
            return None

        self.state = AGIState.PLANNING
        steps = self.plan(goal)

        for step in steps:
            self.act(step)
            goal.progress += 0.25

        if goal.progress >= 1.0:
            self.complete_goal(goal.name)

        self.state = AGIState.IDLE
        return goal.name

    def decide(self, options: List[str]) -> str:
        """决策 - 选择最佳选项"""
        if not options:
            return ""
        scores = {}
        for opt in options:
            scores[opt] = self._evaluate_option(opt)
        return max(scores, key=scores.get)

    def _evaluate_option(self, option: str) -> float:
        """评估选项"""
        score = 0.5
        if any(g.name in option for g in self.goals):
            score += 0.3
        if option in self.beliefs:
            score += 0.2
        return score

    def prioritize_goals(self):
        """目标优先级排序"""
        self._sort_goals()

    def reflect(self) -> Dict:
        """反思 - 元认知"""
        self.state = AGIState.REFLECTING

        reflection = {
            "total_actions": len(self.intentions),
            "beliefs_count": len(self.beliefs),
            "goals_pending": len(self.goals),
            "memory_entries": len(self.memory)
        }

        self.state = AGIState.IDLE
        return reflection
