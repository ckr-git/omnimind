#!/usr/bin/env python
"""LocalMind - 本地隐私助手

用法:
    python lm.py              # 交互模式
    python lm.py add "内容"   # 快速添加
    python lm.py search "查询" # 快速搜索
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from localmind.cli.app import LocalMindCLI


def main():
    cli = LocalMindCLI(data_dir="./data")

    # 如果有命令行参数，直接执行
    if len(sys.argv) > 1:
        cmd = " ".join(sys.argv[1:])
        cli._execute(cmd)
    else:
        # 交互模式
        cli.run()


if __name__ == "__main__":
    main()
