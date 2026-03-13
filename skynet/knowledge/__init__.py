"""知识模块"""

from .base_knowledge import (
    get_all_knowledge,
    get_causal_pairs,
    get_analogies,
    get_kg_triples,
    MATH_KNOWLEDGE,
    PHYSICS_KNOWLEDGE,
    LOGIC_KNOWLEDGE,
    LANGUAGE_KNOWLEDGE,
    COMMON_SENSE
)

from .modern_knowledge import (
    get_all_modern_knowledge,
    get_ai_knowledge,
    get_programming_knowledge,
    AI_KNOWLEDGE,
    PROGRAMMING_KNOWLEDGE,
)

from .knowledge_schema import (
    KnowledgeLevel,
    KnowledgeCategory,
    KnowledgeItem,
    KnowledgeMetadata,
)

from .knowledge_manager import KnowledgeManager
from .knowledge_validator import KnowledgeValidator

__all__ = [
    # 基础知识
    "get_all_knowledge",
    "get_causal_pairs",
    "get_analogies",
    "get_kg_triples",
    "MATH_KNOWLEDGE",
    "PHYSICS_KNOWLEDGE",
    "LOGIC_KNOWLEDGE",
    "LANGUAGE_KNOWLEDGE",
    "COMMON_SENSE",
    # 现代知识
    "get_all_modern_knowledge",
    "get_ai_knowledge",
    "get_programming_knowledge",
    "AI_KNOWLEDGE",
    "PROGRAMMING_KNOWLEDGE",
    # 知识体系
    "KnowledgeLevel",
    "KnowledgeCategory",
    "KnowledgeItem",
    "KnowledgeMetadata",
    "KnowledgeManager",
    "KnowledgeValidator",
]
