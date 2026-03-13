"""网络工具 - 已禁用"""

from ..base import BaseTool, ToolResult, ToolSchema


class WebFetchTool(BaseTool):
    """网页抓取工具 - 已禁用，存在安全风险"""

    name = "web_fetch"
    description = "Fetch content from URL (DISABLED)"

    def _define_parameters(self):
        return [ToolSchema(name="url", description="URL地址")]

    async def execute(self, **kwargs) -> ToolResult:
        return ToolResult(False, error="WebFetchTool 已禁用：存在 SSRF 风险")
