"""工具注册表"""

from typing import Dict, Optional, List
from .base import BaseTool


class ToolRegistry:
    """工具注册表 - 管理所有可用工具"""

    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}

    def register(self, tool: BaseTool):
        """注册工具"""
        self._tools[tool.name] = tool

    def get(self, name: str) -> Optional[BaseTool]:
        """获取工具"""
        return self._tools.get(name)

    def list_tools(self) -> List[str]:
        """列出所有工具"""
        return list(self._tools.keys())

    def get_all_schemas(self) -> List[Dict]:
        """获取所有工具的schema"""
        return [t.get_schema() for t in self._tools.values()]
