"""代码生成器"""


class CodeGen:
    """代码生成"""

    def __init__(self):
        self.templates = {}

    def gen_func(self, name: str, body: str) -> str:
        return f"def {name}():\n    {body}"
