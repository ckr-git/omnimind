"""智能层 - 整合 skynet 的推理能力"""

import sys
from pathlib import Path
from typing import List, Dict, Tuple, Optional

# 添加路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from skynet.agi.metacognition import MetaCognition
from skynet.reasoning.inference import InferenceEngine


class IntelligenceLayer:
    """智能层 - 封装推理和元认知能力"""

    def __init__(self):
        self.metacognition = MetaCognition()
        self._inference_engine = None
        self._knowledge_graph = None
        self._causal_reasoner = None

    def assess_search_quality(self, query: str, results: List[Tuple]) -> Dict:
        """评估搜索结果质量"""
        if not results:
            return {"quality": 0.0, "suggestion": "无结果，尝试换个关键词"}

        scores = [score for _, score in results]
        avg_score = sum(scores) / len(scores)
        top_score = scores[0] if scores else 0

        quality = "high" if top_score > 0.7 else "medium" if top_score > 0.4 else "low"

        return {
            "quality": quality,
            "top_score": top_score,
            "avg_score": avg_score,
            "result_count": len(results),
            "suggestion": self._get_search_suggestion(top_score)
        }

    def _get_search_suggestion(self, score: float) -> str:
        """根据分数给出建议"""
        if score > 0.7:
            return "找到高度相关的结果"
        elif score > 0.4:
            return "结果相关性一般，可尝试更具体的关键词"
        else:
            return "相关性较低，建议换个表达方式"

    def suggest_tags(self, content: str, existing_tags: List[str]) -> List[str]:
        """智能标签推荐"""
        suggested = []
        content_lower = content.lower()

        # 领域关键词映射
        tag_keywords = {
            "python": ["python", "pip", "django", "flask"],
            "javascript": ["javascript", "js", "node", "react", "vue"],
            "ai": ["机器学习", "深度学习", "神经网络", "ai", "ml"],
            "database": ["数据库", "sql", "mysql", "mongodb"],
            "devops": ["docker", "k8s", "kubernetes", "ci/cd"],
            "reading": ["读书", "书籍", "阅读", "笔记"],
            "idea": ["想法", "灵感", "思考", "idea"],
            "todo": ["待办", "todo", "计划", "任务"],
            "work": ["工作", "项目", "会议", "work"],
        }

        for tag, keywords in tag_keywords.items():
            if tag not in existing_tags:
                for kw in keywords:
                    if kw in content_lower:
                        suggested.append(tag)
                        break

        return suggested[:5]

    def suggest_category(self, content: str) -> str:
        """智能分类推荐"""
        content_lower = content.lower()

        categories = {
            "技术": ["代码", "编程", "bug", "api", "函数"],
            "学习": ["学习", "课程", "教程", "笔记"],
            "工作": ["会议", "项目", "任务", "deadline"],
            "生活": ["购物", "旅行", "健康", "运动"],
            "想法": ["想法", "灵感", "思考", "创意"],
        }

        for cat, keywords in categories.items():
            for kw in keywords:
                if kw in content_lower:
                    return cat
        return ""


class NoteKnowledgeGraph:
    """笔记知识图谱"""

    def __init__(self):
        self.entities = set()
        self.relations = []  # (subject, relation, object)
        self.tag_hierarchy = {}  # 标签层次

    def add_note(self, note_id: str, tags: List[str], category: str):
        """添加笔记到图谱"""
        self.entities.add(note_id)

        for tag in tags:
            self.entities.add(tag)
            self.relations.append((note_id, "has_tag", tag))

        if category:
            self.entities.add(category)
            self.relations.append((note_id, "in_category", category))

    def find_related_by_tag(self, note_id: str) -> List[str]:
        """通过标签找相关笔记"""
        # 找到该笔记的标签
        tags = [r[2] for r in self.relations
                if r[0] == note_id and r[1] == "has_tag"]

        # 找有相同标签的其他笔记
        related = set()
        for tag in tags:
            for r in self.relations:
                if r[1] == "has_tag" and r[2] == tag and r[0] != note_id:
                    related.add(r[0])
        return list(related)

    def get_tag_stats(self) -> Dict[str, int]:
        """获取标签统计"""
        stats = {}
        for r in self.relations:
            if r[1] == "has_tag":
                tag = r[2]
                stats[tag] = stats.get(tag, 0) + 1
        return stats

    def get_category_stats(self) -> Dict[str, int]:
        """获取分类统计"""
        stats = {}
        for r in self.relations:
            if r[1] == "in_category":
                cat = r[2]
                stats[cat] = stats.get(cat, 0) + 1
        return stats


class NoteAnalyzer:
    """笔记分析器 - 提取实体和关系"""

    def __init__(self):
        import re
        self.re = re

    def extract_entities(self, content: str) -> List[str]:
        """提取实体"""
        entities = []
        # 提取引号内容
        quoted = self.re.findall(r'[「」""](.+?)[「」""]', content)
        entities.extend(quoted)
        # 提取书名号内容
        books = self.re.findall(r'《(.+?)》', content)
        entities.extend(books)
        return entities

    def extract_relations(self, content: str) -> List[Tuple[str, str, str]]:
        """提取关系"""
        relations = []
        # "X是Y" 模式
        is_matches = self.re.findall(r'(.+?)是(.+?)(?:[，。,.]|$)', content)
        for subj, obj in is_matches:
            if len(subj) < 20 and len(obj) < 20:
                relations.append((subj.strip(), "是", obj.strip()))
        return relations

    def summarize(self, content: str, max_len: int = 50) -> str:
        """生成摘要"""
        # 取第一句
        sentences = self.re.split(r'[。！？.!?]', content)
        if sentences:
            first = sentences[0].strip()
            if len(first) > max_len:
                return first[:max_len] + "..."
            return first
        return content[:max_len] + "..." if len(content) > max_len else content


class DailyReview:
    """每日回顾 - 整合元认知"""

    def __init__(self):
        self.metacognition = MetaCognition()

    def generate_review(self, notes: List, stats: Dict) -> Dict:
        """生成每日回顾"""
        return {
            "note_count": len(notes),
            "productivity": self._assess_productivity(len(notes)),
            "top_tags": stats.get("top_tags", []),
            "suggestion": self._get_suggestion(len(notes))
        }

    def _assess_productivity(self, count: int) -> str:
        """评估生产力"""
        if count >= 10:
            return "高"
        elif count >= 5:
            return "中"
        elif count >= 1:
            return "低"
        return "无"

    def _get_suggestion(self, count: int) -> str:
        """获取建议"""
        if count == 0:
            return "今天还没有记录，试着写点什么吧"
        elif count < 3:
            return "继续保持记录习惯"
        else:
            return "记录充实，可以回顾整理一下"
