"""任务分解器 - 智能任务规划"""

from typing import List, Dict


class TaskDecomposer:
    """任务分解"""

    def __init__(self):
        self.subtasks = []
        self._init_templates()

    def _init_templates(self):
        """初始化任务模板"""
        self.templates = {
            "create": ["Define requirements", "Design structure", "Implement", "Test"],
            "build": ["Gather materials", "Plan architecture", "Construct", "Validate"],
            "fix": ["Identify problem", "Analyze cause", "Apply fix", "Verify solution"],
            "analyze": ["Collect data", "Process information", "Draw conclusions"],
            "write": ["Outline content", "Draft text", "Review and edit"],
            "default": ["Analyze task", "Plan approach", "Execute", "Verify"]
        }

    def _detect_task_type(self, task: str) -> str:
        """检测任务类型"""
        task_lower = task.lower()
        for task_type in self.templates:
            if task_type in task_lower:
                return task_type
        return "default"

    def decompose(self, task: str) -> List[str]:
        """分解任务为子步骤"""
        task_type = self._detect_task_type(task)
        template = self.templates.get(task_type, self.templates["default"])

        self.subtasks = []
        for i, step in enumerate(template, 1):
            self.subtasks.append(f"Step {i}: {step}")

        return self.subtasks
