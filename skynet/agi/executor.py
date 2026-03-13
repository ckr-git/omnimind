"""自主任务执行器"""

from typing import List, Dict, Optional
from enum import Enum


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"


class TaskExecutor:
    """自主任务执行器"""

    def __init__(self):
        self.tasks: List[Dict] = []
        self.current = None

    def add_task(self, name: str, steps: List[str]):
        """添加任务"""
        task = {"name": name, "steps": steps, "status": TaskStatus.PENDING}
        self.tasks.append(task)

    def execute_next(self) -> Optional[str]:
        """执行下一个任务"""
        for task in self.tasks:
            if task["status"] == TaskStatus.PENDING:
                task["status"] = TaskStatus.RUNNING
                self.current = task
                return task["name"]
        return None

    def complete_current(self):
        """完成当前任务"""
        if self.current:
            self.current["status"] = TaskStatus.DONE
            self.current = None

    def get_status(self) -> Dict:
        """获取状态"""
        done = sum(1 for t in self.tasks if t["status"] == TaskStatus.DONE)
        return {"total": len(self.tasks), "done": done}
