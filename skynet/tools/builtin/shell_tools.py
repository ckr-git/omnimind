"""Shell工具 - 已禁用"""

from ..base import BaseTool, ToolResult, ToolSchema


class ShellTool(BaseTool):
    """执行Shell命令 - 已禁用，存在安全风险"""

    name = "shell"
    description = "Execute shell command (DISABLED)"

    def _define_parameters(self):
        return [ToolSchema(name="cmd", description="命令")]

    async def execute(self, **kwargs) -> ToolResult:
        return ToolResult(False, error="ShellTool 已禁用：存在任意命令执行风险")
