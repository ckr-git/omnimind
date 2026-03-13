"""工具基类"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from dataclasses import dataclass, field


@dataclass
class ToolResult:
    """工具执行结果"""
    success: bool
    data: Any = None
    error: str = None


@dataclass
class ToolSchema:
    """工具参数定义"""
    name: str
    param_type: str = "string"
    description: str = ""
    required: bool = True


class BaseTool(ABC):
    """工具基类"""

    name: str = "base_tool"
    description: str = ""
    parameters: list = field(default_factory=list)

    def __init__(self):
        self.parameters = self._define_parameters()

    def _define_parameters(self) -> list:
        """定义工具参数，子类可覆盖"""
        return []

    @abstractmethod
    async def execute(self, **kwargs) -> ToolResult:
        """执行工具，参数通过 kwargs 传入"""
        pass

    def parse_input(self, raw_input: str) -> Dict[str, Any]:
        """从原始输入解析参数"""
        # 默认实现：提取第一个参数
        if not self.parameters:
            return {"input": raw_input}

        # 简单解析：去除工具名，剩余作为主参数
        text = raw_input.lower()
        for trigger in [self.name, self.name.replace("_", " ")]:
            if trigger in text:
                text = text.replace(trigger, "").strip()
                break

        # 返回第一个参数
        if self.parameters:
            return {self.parameters[0].name: text.strip()}
        return {"input": text.strip()}

    def get_schema(self) -> Dict:
        """获取工具参数schema"""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": [
                {"name": p.name, "type": p.param_type, "required": p.required}
                for p in self.parameters
            ]
        }
