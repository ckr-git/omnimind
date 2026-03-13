"""执行器 - 执行实际操作"""

import subprocess
from typing import Dict, Any


class Executor:
    """命令执行器"""

    def __init__(self):
        self.history = []

    def run(self, cmd: str) -> Dict:
        try:
            r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
            self.history.append({"cmd": cmd, "ok": True})
            return {"ok": True, "out": r.stdout}
        except Exception as e:
            self.history.append({"cmd": cmd, "ok": False})
            return {"ok": False, "err": str(e)}
