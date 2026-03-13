"""日志系统"""

import logging
from datetime import datetime


class Logger:
    """统一日志管理"""

    def __init__(self, name: str = "omnimind"):
        self._logger = logging.getLogger(name)
        self._logger.setLevel(logging.DEBUG)

    def info(self, msg: str):
        self._logger.info(f"[{datetime.now()}] {msg}")

    def error(self, msg: str):
        self._logger.error(f"[{datetime.now()}] {msg}")

    def debug(self, msg: str):
        self._logger.debug(f"[{datetime.now()}] {msg}")
