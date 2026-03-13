"""知识管理器 - 管理知识的增删改查、分类、元数据"""

import json
import hashlib
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from datetime import datetime

from .knowledge_schema import (
    KnowledgeItem, KnowledgeMetadata, KnowledgeRelation,
    KnowledgeLevel, KnowledgeCategory, ConfidenceLevel
)


class KnowledgeManager:
    """知识管理器 - 结构化知识系统的核心"""

    def __init__(self, storage_path: str = "./knowledge_store.json"):
        self.storage_path = Path(storage_path)
        self.items: Dict[str, KnowledgeItem] = {}
        self.relations: List[KnowledgeRelation] = []
        self.category_index: Dict[str, List[str]] = {}
        self.level_index: Dict[str, List[str]] = {}
        self._load()

    def _generate_id(self, content: str) -> str:
        """生成知识ID"""
        hash_obj = hashlib.md5(content.encode('utf-8'))
        return f"k_{hash_obj.hexdigest()[:12]}"

    def _load(self):
        """加载知识库"""
        if not self.storage_path.exists():
            return
        try:
            with open(self.storage_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            for item_data in data.get("items", []):
                item = KnowledgeItem.from_dict(item_data)
                self.items[item.id] = item
                self._index_item(item)
            for rel_data in data.get("relations", []):
                rel = KnowledgeRelation(**rel_data)
                self.relations.append(rel)
        except (json.JSONDecodeError, KeyError):
            pass

    def _save(self):
        """保存知识库"""
        data = {
            "items": [item.to_dict() for item in self.items.values()],
            "relations": [
                {"source_id": r.source_id, "target_id": r.target_id,
                 "relation_type": r.relation_type, "strength": r.strength}
                for r in self.relations
            ],
            "updated_at": datetime.now().isoformat()
        }
        with open(self.storage_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _index_item(self, item: KnowledgeItem):
        """索引知识条目"""
        cat_key = item.category.value
        if cat_key not in self.category_index:
            self.category_index[cat_key] = []
        if item.id not in self.category_index[cat_key]:
            self.category_index[cat_key].append(item.id)

        level_key = item.level.value
        if level_key not in self.level_index:
            self.level_index[level_key] = []
        if item.id not in self.level_index[level_key]:
            self.level_index[level_key].append(item.id)

    # ========== 增删改查 ==========

    def add(
        self,
        content: str,
        level: KnowledgeLevel,
        category: KnowledgeCategory,
        source: str = "user",
        confidence: float = 0.8,
        tags: List[str] = None,
        subject: str = None,
        predicate: str = None,
        obj: str = None,
    ) -> str:
        """添加知识"""
        kid = self._generate_id(content)
        if kid in self.items:
            return kid

        metadata = KnowledgeMetadata(
            source=source,
            confidence=confidence,
            tags=tags or [],
        )
        item = KnowledgeItem(
            id=kid,
            content=content,
            level=level,
            category=category,
            metadata=metadata,
            subject=subject,
            predicate=predicate,
            object=obj,
        )
        self.items[kid] = item
        self._index_item(item)
        self._save()
        return kid

    def get(self, kid: str) -> Optional[KnowledgeItem]:
        """获取知识"""
        return self.items.get(kid)

    def update(self, kid: str, content: str = None, confidence: float = None) -> bool:
        """更新知识"""
        if kid not in self.items:
            return False
        item = self.items[kid]
        if content:
            item.content = content
        if confidence is not None:
            item.metadata.confidence = confidence
        item.metadata.updated_at = datetime.now().isoformat()
        item.metadata.version += 1
        self._save()
        return True

    def delete(self, kid: str) -> bool:
        """删除知识"""
        if kid not in self.items:
            return False
        item = self.items.pop(kid)
        cat_key = item.category.value
        if cat_key in self.category_index and kid in self.category_index[cat_key]:
            self.category_index[cat_key].remove(kid)
        level_key = item.level.value
        if level_key in self.level_index and kid in self.level_index[level_key]:
            self.level_index[level_key].remove(kid)
        self.relations = [r for r in self.relations if r.source_id != kid and r.target_id != kid]
        self._save()
        return True

    # ========== 查询方法 ==========

    def query_by_category(self, category: KnowledgeCategory) -> List[KnowledgeItem]:
        """按类别查询"""
        ids = self.category_index.get(category.value, [])
        return [self.items[kid] for kid in ids if kid in self.items]

    def query_by_level(self, level: KnowledgeLevel) -> List[KnowledgeItem]:
        """按层级查询"""
        ids = self.level_index.get(level.value, [])
        return [self.items[kid] for kid in ids if kid in self.items]

    def search(self, keyword: str) -> List[KnowledgeItem]:
        """关键词搜索"""
        keyword = keyword.lower()
        results = []
        for item in self.items.values():
            if keyword in item.content.lower():
                results.append(item)
        return results

    def get_all_contents(self) -> List[str]:
        """获取所有知识内容"""
        return [item.content for item in self.items.values()]

    # ========== 关系管理 ==========

    def add_relation(
        self,
        source_id: str,
        target_id: str,
        relation_type: str,
        strength: float = 1.0
    ) -> bool:
        """添加知识关系"""
        if source_id not in self.items or target_id not in self.items:
            return False
        rel = KnowledgeRelation(source_id, target_id, relation_type, strength)
        self.relations.append(rel)
        self._save()
        return True

    def get_related(self, kid: str) -> List[Tuple[str, KnowledgeItem]]:
        """获取相关知识"""
        results = []
        for rel in self.relations:
            if rel.source_id == kid and rel.target_id in self.items:
                results.append((rel.relation_type, self.items[rel.target_id]))
            elif rel.target_id == kid and rel.source_id in self.items:
                results.append((rel.relation_type, self.items[rel.source_id]))
        return results

    # ========== 批量操作 ==========

    def add_batch(
        self,
        items: List[Dict],
        level: KnowledgeLevel,
        category: KnowledgeCategory,
        source: str = "batch"
    ) -> List[str]:
        """批量添加知识"""
        ids = []
        for item in items:
            content = item.get("content", item) if isinstance(item, dict) else item
            kid = self.add(content, level, category, source=source)
            ids.append(kid)
        return ids

    def count(self) -> int:
        """知识总数"""
        return len(self.items)

    def stats(self) -> Dict:
        """统计信息"""
        return {
            "total": len(self.items),
            "by_level": {k: len(v) for k, v in self.level_index.items()},
            "by_category": {k: len(v) for k, v in self.category_index.items()},
            "relations": len(self.relations),
        }
