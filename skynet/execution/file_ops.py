"""文件操作器"""

from pathlib import Path


class FileOps:
    """文件操作"""

    def read(self, path: str) -> str:
        return Path(path).read_text(encoding="utf-8")

    def write(self, path: str, content: str):
        Path(path).write_text(content, encoding="utf-8")
