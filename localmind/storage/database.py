"""SQLite 数据库封装"""

import sqlite3
import json
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, asdict


@dataclass
class NoteRecord:
    """笔记记录"""
    id: str
    content: str
    title: str
    tags: str  # JSON 字符串
    category: str
    source: str
    created_at: str
    updated_at: str
    metadata: str  # JSON 字符串

    def get_tags(self) -> List[str]:
        """获取标签列表"""
        try:
            return json.loads(self.tags) if self.tags else []
        except json.JSONDecodeError:
            return []

    def get_metadata(self) -> Dict:
        """获取元数据"""
        try:
            return json.loads(self.metadata) if self.metadata else {}
        except json.JSONDecodeError:
            return {}


class Database:
    """SQLite 数据库管理"""

    def __init__(self, db_path: str = "./data/notes.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        """获取数据库连接"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """初始化数据库表"""
        with self._get_conn() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id TEXT PRIMARY KEY,
                    content TEXT NOT NULL,
                    title TEXT,
                    tags TEXT DEFAULT '[]',
                    category TEXT DEFAULT '',
                    source TEXT DEFAULT 'manual',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    metadata TEXT DEFAULT '{}'
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_notes_created
                ON notes(created_at DESC)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_notes_category
                ON notes(category)
            """)
            conn.commit()

    def insert_note(self, note: NoteRecord) -> bool:
        """插入笔记"""
        try:
            with self._get_conn() as conn:
                conn.execute("""
                    INSERT INTO notes
                    (id, content, title, tags, category, source, created_at, updated_at, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    note.id, note.content, note.title, note.tags,
                    note.category, note.source, note.created_at,
                    note.updated_at, note.metadata
                ))
                conn.commit()
            return True
        except sqlite3.Error:
            return False

    def get_note(self, note_id: str) -> Optional[NoteRecord]:
        """获取单条笔记"""
        with self._get_conn() as conn:
            row = conn.execute(
                "SELECT * FROM notes WHERE id = ?", (note_id,)
            ).fetchone()
            if row:
                return NoteRecord(**dict(row))
        return None

    def update_note(self, note_id: str, **kwargs) -> bool:
        """更新笔记"""
        if not kwargs:
            return False
        kwargs['updated_at'] = datetime.now().isoformat()

        fields = ', '.join(f"{k} = ?" for k in kwargs.keys())
        values = list(kwargs.values()) + [note_id]

        try:
            with self._get_conn() as conn:
                conn.execute(
                    f"UPDATE notes SET {fields} WHERE id = ?", values
                )
                conn.commit()
            return True
        except sqlite3.Error:
            return False

    def delete_note(self, note_id: str) -> bool:
        """删除笔记"""
        try:
            with self._get_conn() as conn:
                conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
                conn.commit()
            return True
        except sqlite3.Error:
            return False

    def list_notes(
        self,
        limit: int = 20,
        offset: int = 0,
        category: str = None,
        tag: str = None,
        date_from: str = None,
        date_to: str = None
    ) -> List[NoteRecord]:
        """列出笔记"""
        query = "SELECT * FROM notes WHERE 1=1"
        params = []

        if category:
            query += " AND category = ?"
            params.append(category)
        if tag:
            query += " AND tags LIKE ?"
            params.append(f'%"{tag}"%')
        if date_from:
            query += " AND created_at >= ?"
            params.append(date_from)
        if date_to:
            query += " AND created_at <= ?"
            params.append(date_to)

        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        with self._get_conn() as conn:
            rows = conn.execute(query, params).fetchall()
            return [NoteRecord(**dict(row)) for row in rows]

    def count_notes(self, category: str = None) -> int:
        """统计笔记数量"""
        query = "SELECT COUNT(*) FROM notes"
        params = []
        if category:
            query += " WHERE category = ?"
            params.append(category)

        with self._get_conn() as conn:
            return conn.execute(query, params).fetchone()[0]

    def get_all_tags(self) -> List[str]:
        """获取所有标签"""
        tags = set()
        with self._get_conn() as conn:
            rows = conn.execute("SELECT tags FROM notes").fetchall()
            for row in rows:
                try:
                    tag_list = json.loads(row[0]) if row[0] else []
                    tags.update(tag_list)
                except json.JSONDecodeError:
                    pass
        return sorted(list(tags))

    def get_all_categories(self) -> List[str]:
        """获取所有分类"""
        with self._get_conn() as conn:
            rows = conn.execute(
                "SELECT DISTINCT category FROM notes WHERE category != ''"
            ).fetchall()
            return [row[0] for row in rows]

    def search_by_keyword(self, keyword: str, limit: int = 20) -> List[NoteRecord]:
        """关键词搜索"""
        with self._get_conn() as conn:
            rows = conn.execute(
                """SELECT * FROM notes
                   WHERE content LIKE ? OR title LIKE ?
                   ORDER BY created_at DESC LIMIT ?""",
                (f'%{keyword}%', f'%{keyword}%', limit)
            ).fetchall()
            return [NoteRecord(**dict(row)) for row in rows]
