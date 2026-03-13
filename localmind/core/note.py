"""笔记管理器"""

import uuid
import json
import sys
from pathlib import Path
from datetime import datetime, date
from typing import List, Optional, Dict, Tuple
from dataclasses import dataclass, asdict

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from skynet.memory.vector_store import VectorStore
from localmind.storage.database import Database, NoteRecord
from localmind.config import get_config
from localmind.core.intelligence import (
    IntelligenceLayer, NoteKnowledgeGraph, NoteAnalyzer, DailyReview
)


@dataclass
class Note:
    """笔记对象"""
    id: str
    content: str
    title: str
    tags: List[str]
    category: str
    source: str
    created_at: datetime
    updated_at: datetime
    metadata: Dict

    @classmethod
    def from_record(cls, record: NoteRecord) -> "Note":
        """从数据库记录创建"""
        return cls(
            id=record.id,
            content=record.content,
            title=record.title,
            tags=record.get_tags(),
            category=record.category,
            source=record.source,
            created_at=datetime.fromisoformat(record.created_at),
            updated_at=datetime.fromisoformat(record.updated_at),
            metadata=record.get_metadata()
        )

    def to_record(self) -> NoteRecord:
        """转换为数据库记录"""
        return NoteRecord(
            id=self.id,
            content=self.content,
            title=self.title,
            tags=json.dumps(self.tags, ensure_ascii=False),
            category=self.category,
            source=self.source,
            created_at=self.created_at.isoformat(),
            updated_at=self.updated_at.isoformat(),
            metadata=json.dumps(self.metadata, ensure_ascii=False)
        )


class NoteManager:
    """笔记管理器 - 核心功能"""

    def __init__(self, data_dir: str = "./data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        # 初始化数据库
        self.db = Database(str(self.data_dir / "notes.db"))

        # 初始化向量存储
        self.vector_store = VectorStore(
            storage_path=str(self.data_dir / "vectors.json"),
            embedder="auto"
        )

        # 初始化智能层
        self.intelligence = IntelligenceLayer()
        self.knowledge_graph = NoteKnowledgeGraph()
        self.analyzer = NoteAnalyzer()
        self.daily_review = DailyReview()

    def add(
        self,
        content: str,
        title: str = None,
        tags: List[str] = None,
        category: str = "",
        source: str = "manual"
    ) -> Note:
        """添加笔记"""
        now = datetime.now()
        note_id = str(uuid.uuid4())[:8]

        # 自动生成标题
        if not title:
            title = self._generate_title(content)

        # 自动提取标签
        if tags is None:
            tags = self._extract_tags(content)
            # 智能标签推荐
            suggested = self.intelligence.suggest_tags(content, tags)
            tags.extend(suggested)

        # 智能分类
        if not category:
            category = self.intelligence.suggest_category(content)

        note = Note(
            id=note_id,
            content=content,
            title=title,
            tags=tags,
            category=category,
            source=source,
            created_at=now,
            updated_at=now,
            metadata={}
        )

        # 保存到数据库
        self.db.insert_note(note.to_record())

        # 添加到向量存储
        self.vector_store.add(
            content=content,
            metadata={"note_id": note_id, "title": title},
            doc_id=note_id
        )

        # 添加到知识图谱
        self.knowledge_graph.add_note(note_id, tags, category)

        return note

    def search(self, query: str, top_k: int = 10) -> List[Tuple[Note, float]]:
        """语义搜索"""
        results = self.vector_store.search(query, top_k=top_k)
        notes = []
        for doc, score in results:
            note_id = doc.metadata.get("note_id", doc.id)
            record = self.db.get_note(note_id)
            if record:
                notes.append((Note.from_record(record), score))
        return notes

    def search_with_quality(self, query: str, top_k: int = 10) -> Dict:
        """带质量评估的搜索"""
        results = self.search(query, top_k)
        quality = self.intelligence.assess_search_quality(query, results)
        return {
            "results": results,
            "quality": quality
        }

    def get(self, note_id: str) -> Optional[Note]:
        """获取笔记"""
        record = self.db.get_note(note_id)
        if record:
            return Note.from_record(record)
        return None

    def list(
        self,
        limit: int = 20,
        offset: int = 0,
        category: str = None,
        tag: str = None,
        today: bool = False
    ) -> List[Note]:
        """列出笔记"""
        date_from = None
        if today:
            date_from = date.today().isoformat()

        records = self.db.list_notes(
            limit=limit,
            offset=offset,
            category=category,
            tag=tag,
            date_from=date_from
        )
        return [Note.from_record(r) for r in records]

    def update(self, note_id: str, **kwargs) -> bool:
        """更新笔记"""
        # 处理 tags
        if 'tags' in kwargs and isinstance(kwargs['tags'], list):
            kwargs['tags'] = json.dumps(kwargs['tags'], ensure_ascii=False)

        success = self.db.update_note(note_id, **kwargs)

        # 更新向量存储
        if success and 'content' in kwargs:
            self.vector_store.delete(note_id)
            note = self.get(note_id)
            if note:
                self.vector_store.add(
                    content=note.content,
                    metadata={"note_id": note_id, "title": note.title},
                    doc_id=note_id
                )
        return success

    def delete(self, note_id: str) -> bool:
        """删除笔记"""
        success = self.db.delete_note(note_id)
        if success:
            self.vector_store.delete(note_id)
        return success

    def related(self, note_id: str, top_k: int = 5) -> List[Tuple[Note, float]]:
        """查找相关笔记"""
        note = self.get(note_id)
        if not note:
            return []

        results = self.vector_store.search(note.content, top_k=top_k + 1)
        notes = []
        for doc, score in results:
            doc_note_id = doc.metadata.get("note_id", doc.id)
            if doc_note_id != note_id:  # 排除自己
                record = self.db.get_note(doc_note_id)
                if record:
                    notes.append((Note.from_record(record), score))
        return notes[:top_k]

    def get_tags(self) -> List[str]:
        """获取所有标签"""
        return self.db.get_all_tags()

    def get_categories(self) -> List[str]:
        """获取所有分类"""
        return self.db.get_all_categories()

    def count(self) -> int:
        """统计笔记数量"""
        return self.db.count_notes()

    def _generate_title(self, content: str) -> str:
        """自动生成标题"""
        # 取第一行或前30个字符
        first_line = content.split('\n')[0].strip()
        if len(first_line) > 30:
            return first_line[:30] + "..."
        return first_line if first_line else "无标题"

    def _extract_tags(self, content: str) -> List[str]:
        """自动提取标签"""
        tags = []
        # 提取 #tag 格式
        import re
        matches = re.findall(r'#(\w+)', content)
        tags.extend(matches[:5])  # 最多5个
        return tags

    def analyze(self, note_id: str) -> Dict:
        """分析笔记"""
        note = self.get(note_id)
        if not note:
            return {}

        return {
            "entities": self.analyzer.extract_entities(note.content),
            "relations": self.analyzer.extract_relations(note.content),
            "summary": self.analyzer.summarize(note.content)
        }

    def get_daily_review(self) -> Dict:
        """获取每日回顾"""
        today_notes = self.list(today=True)
        stats = {
            "top_tags": self.get_tags()[:5]
        }
        return self.daily_review.generate_review(today_notes, stats)

    def get_related_by_tag(self, note_id: str) -> List[str]:
        """通过标签找相关笔记"""
        return self.knowledge_graph.find_related_by_tag(note_id)

    def get_tag_stats(self) -> Dict[str, int]:
        """获取标签统计"""
        return self.knowledge_graph.get_tag_stats()

    def get_category_stats(self) -> Dict[str, int]:
        """获取分类统计"""
        return self.knowledge_graph.get_category_stats()
