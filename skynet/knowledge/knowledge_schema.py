"""知识体系架构 - 分层结构化知识系统

知识分类体系:
├── 基础知识 (FOUNDATIONAL) - 不变的基本事实
├── 领域知识 (DOMAIN) - 缓慢更新的专业知识
├── 时事知识 (TEMPORAL) - 频繁更新的时效性知识
└── 元知识 (META) - 知识的知识
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set
from datetime import datetime


class KnowledgeLevel(Enum):
    """知识层级"""
    FOUNDATIONAL = "foundational"  # 基础知识 - 数学、物理、逻辑等不变事实
    DOMAIN = "domain"              # 领域知识 - 科学、技术、人文等专业知识
    TEMPORAL = "temporal"          # 时事知识 - 新闻、事件、趋势等时效性知识
    META = "meta"                  # 元知识 - 关于知识本身的知识


class KnowledgeCategory(Enum):
    """知识类别"""
    # 基础知识类别
    MATH = "math"
    PHYSICS = "physics"
    LOGIC = "logic"
    LANGUAGE = "language"
    COMMON_SENSE = "common_sense"

    # 领域知识类别
    COMPUTER_SCIENCE = "computer_science"
    ARTIFICIAL_INTELLIGENCE = "ai"
    PROGRAMMING = "programming"
    BIOLOGY = "biology"
    CHEMISTRY = "chemistry"
    GEOGRAPHY = "geography"
    HISTORY = "history"
    ECONOMICS = "economics"
    PHILOSOPHY = "philosophy"

    # 时事知识类别
    TECHNOLOGY_TRENDS = "tech_trends"
    CURRENT_EVENTS = "current_events"
    PRODUCTS = "products"
    COMPANIES = "companies"
    PEOPLE = "people"

    # 元知识类别
    KNOWLEDGE_SOURCE = "knowledge_source"
    KNOWLEDGE_RELATION = "knowledge_relation"


class ConfidenceLevel(Enum):
    """可信度等级"""
    VERIFIED = 1.0      # 已验证 - 多来源确认
    HIGH = 0.8          # 高可信 - 权威来源
    MEDIUM = 0.6        # 中等 - 一般来源
    LOW = 0.4           # 低可信 - 单一来源
    UNCERTAIN = 0.2     # 不确定 - 待验证


@dataclass
class KnowledgeMetadata:
    """知识元数据"""
    source: str = "unknown"              # 来源
    created_at: str = ""                 # 创建时间
    updated_at: str = ""                 # 更新时间
    confidence: float = 0.8              # 可信度 0-1
    version: int = 1                     # 版本号
    language: str = "zh"                 # 语言
    tags: List[str] = field(default_factory=list)  # 标签
    related_ids: List[str] = field(default_factory=list)  # 关联知识ID

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if not self.updated_at:
            self.updated_at = self.created_at


@dataclass
class KnowledgeItem:
    """知识条目"""
    id: str                              # 唯一标识
    content: str                         # 知识内容
    level: KnowledgeLevel                # 知识层级
    category: KnowledgeCategory          # 知识类别
    metadata: KnowledgeMetadata = field(default_factory=KnowledgeMetadata)

    # 结构化字段（可选）
    subject: Optional[str] = None        # 主体
    predicate: Optional[str] = None      # 谓词/关系
    object: Optional[str] = None         # 客体

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "id": self.id,
            "content": self.content,
            "level": self.level.value,
            "category": self.category.value,
            "metadata": {
                "source": self.metadata.source,
                "created_at": self.metadata.created_at,
                "updated_at": self.metadata.updated_at,
                "confidence": self.metadata.confidence,
                "version": self.metadata.version,
                "language": self.metadata.language,
                "tags": self.metadata.tags,
                "related_ids": self.metadata.related_ids,
            },
            "subject": self.subject,
            "predicate": self.predicate,
            "object": self.object,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "KnowledgeItem":
        """从字典创建"""
        metadata = KnowledgeMetadata(
            source=data.get("metadata", {}).get("source", "unknown"),
            created_at=data.get("metadata", {}).get("created_at", ""),
            updated_at=data.get("metadata", {}).get("updated_at", ""),
            confidence=data.get("metadata", {}).get("confidence", 0.8),
            version=data.get("metadata", {}).get("version", 1),
            language=data.get("metadata", {}).get("language", "zh"),
            tags=data.get("metadata", {}).get("tags", []),
            related_ids=data.get("metadata", {}).get("related_ids", []),
        )
        return cls(
            id=data["id"],
            content=data["content"],
            level=KnowledgeLevel(data["level"]),
            category=KnowledgeCategory(data["category"]),
            metadata=metadata,
            subject=data.get("subject"),
            predicate=data.get("predicate"),
            object=data.get("object"),
        )


@dataclass
class KnowledgeRelation:
    """知识关系"""
    source_id: str                       # 源知识ID
    target_id: str                       # 目标知识ID
    relation_type: str                   # 关系类型
    strength: float = 1.0                # 关系强度 0-1

    # 关系类型常量
    CAUSES = "causes"                    # 因果关系
    IMPLIES = "implies"                  # 蕴含关系
    CONTRADICTS = "contradicts"          # 矛盾关系
    SUPPORTS = "supports"                # 支持关系
    EXTENDS = "extends"                  # 扩展关系
    SUPERSEDES = "supersedes"            # 替代关系
    RELATED_TO = "related_to"            # 相关关系


# 知识层级配置
LEVEL_CONFIG = {
    KnowledgeLevel.FOUNDATIONAL: {
        "update_frequency": "never",      # 更新频率
        "retention": "permanent",         # 保留策略
        "priority": 1.0,                  # 优先级
    },
    KnowledgeLevel.DOMAIN: {
        "update_frequency": "yearly",
        "retention": "long_term",
        "priority": 0.8,
    },
    KnowledgeLevel.TEMPORAL: {
        "update_frequency": "daily",
        "retention": "short_term",
        "priority": 0.6,
    },
    KnowledgeLevel.META: {
        "update_frequency": "on_change",
        "retention": "permanent",
        "priority": 0.9,
    },
}
