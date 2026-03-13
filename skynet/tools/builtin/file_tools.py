"""内置工具 - 文件系统操作"""

from pathlib import Path
from ..base import BaseTool, ToolResult, ToolSchema


class ReadFileTool(BaseTool):
    """读取文件工具"""

    name = "read_file"
    description = "读取指定路径的文件内容"

    def _define_parameters(self):
        return [ToolSchema(name="path", description="文件路径")]

    async def execute(self, **kwargs) -> ToolResult:
        path = kwargs.get("path", "")
        try:
            p = Path(path)
            if not p.exists():
                return ToolResult(False, error=f"文件不存在: {path}")
            content = p.read_text(encoding="utf-8")
            return ToolResult(True, data=content)
        except Exception as e:
            return ToolResult(False, error=str(e))
