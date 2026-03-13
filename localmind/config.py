"""配置管理"""

import json
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class Config:
    """LocalMind 配置"""
    # 数据目录
    data_dir: str = "./data"

    # 嵌入模型
    embedder: str = "auto"  # auto, sentence-transformers, fallback
    embedder_model: str = "paraphrase-multilingual-MiniLM-L12-v2"

    # 搜索设置
    search_top_k: int = 10
    search_threshold: float = 0.3
    related_top_k: int = 5

    # 自动标签
    auto_tag: bool = True

    # 界面
    page_size: int = 20


class ConfigManager:
    """配置管理器"""

    def __init__(self, config_path: Optional[str] = None):
        self.config_path = Path(config_path or "./data/config.json")
        self.config = self._load()

    def _load(self) -> Config:
        """加载配置"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return Config(**data)
            except (json.JSONDecodeError, TypeError):
                pass
        return Config()

    def save(self):
        """保存配置"""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(asdict(self.config), f, ensure_ascii=False, indent=2)

    def get(self, key: str, default=None):
        """获取配置项"""
        return getattr(self.config, key, default)

    def set(self, key: str, value):
        """设置配置项"""
        if hasattr(self.config, key):
            setattr(self.config, key, value)
            self.save()


# 全局配置实例
_config_manager: Optional[ConfigManager] = None


def get_config() -> Config:
    """获取全局配置"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager.config


def init_config(config_path: str = None):
    """初始化配置"""
    global _config_manager
    _config_manager = ConfigManager(config_path)
    return _config_manager.config
