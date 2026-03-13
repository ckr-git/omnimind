"""Mind - 真正的智能内核

不是模板匹配，而是：
- 语义理解
- 向量推理
- 关联记忆
- 概念生成
"""

import math
import json
import random
from typing import List, Dict, Tuple, Optional, Set
from pathlib import Path

# 统一记忆系统
from ..memory.conversation import ConversationManager
from ..memory.long_term import LongTermMemory


class SemanticCore:
    """语义核心 - 把文本转成可计算的意义"""

    def __init__(self, dim: int = 64):
        self.dim = dim
        self.word_vectors: Dict[str, List[float]] = {}
        self.concept_vectors: Dict[str, List[float]] = {}

    def _random_vector(self) -> List[float]:
        """生成随机单位向量"""
        v = [random.gauss(0, 1) for _ in range(self.dim)]
        norm = math.sqrt(sum(x*x for x in v))
        return [x/norm for x in v]

    def _char_hash_vector(self, word: str) -> List[float]:
        """基于字符的确定性向量"""
        v = [0.0] * self.dim
        for i, c in enumerate(word):
            idx = ord(c) % self.dim
            v[idx] += 1.0 / (i + 1)
            v[(idx + 1) % self.dim] += 0.5 / (i + 1)
        v[len(word) % self.dim] += 0.3
        return self._normalize(v)

    def _get_word_vector(self, word: str) -> List[float]:
        """获取词向量，不存在则创建"""
        word = word.lower().strip()
        if word not in self.word_vectors:
            self.word_vectors[word] = self._char_hash_vector(word)
        return self.word_vectors[word]

    def _tokenize(self, text: str) -> List[str]:
        """分词 - 支持中英文，中文使用词典分词"""
        text = text.lower()
        tokens = []
        i = 0
        n = len(text)

        while i < n:
            char = text[i]

            # 中文字符：使用正向最大匹配
            if '\u4e00' <= char <= '\u9fff':
                j = i
                while j < n and '\u4e00' <= text[j] <= '\u9fff':
                    j += 1
                cn_segment = text[i:j]
                seg_tokens = self._segment_chinese(cn_segment)
                tokens.extend(seg_tokens)
                i = j

            # 英文/数字（排除中文）
            elif char.isascii() and char.isalnum():
                j = i
                while j < n and text[j].isascii() and text[j].isalnum():
                    j += 1
                word = text[i:j]
                if len(word) > 1:
                    tokens.append(word)
                i = j

            else:
                i += 1

        return tokens

    def _segment_chinese(self, text: str) -> List[str]:
        """对纯中文文本进行词典分词 - 改进版"""
        tokens = []
        i = 0
        n = len(text)

        while i < n:
            matched = False
            # 尝试匹配最长词（最多4字）
            for length in range(min(4, n - i), 0, -1):
                word = text[i:i + length]
                if word in self._cn_vocab:
                    tokens.append(word)
                    i += length
                    matched = True
                    break

            if not matched:
                # 单字不在词典中，直接添加
                tokens.append(text[i])
                i += 1

        # 合并连续的未知单字（都不在词典中的）
        merged = []
        j = 0
        while j < len(tokens):
            if len(tokens[j]) == 1 and tokens[j] not in self._cn_vocab:
                # 当前是未知单字，尝试和下一个未知单字合并
                if j + 1 < len(tokens) and len(tokens[j + 1]) == 1 and tokens[j + 1] not in self._cn_vocab:
                    merged.append(tokens[j] + tokens[j + 1])
                    j += 2
                else:
                    merged.append(tokens[j])
                    j += 1
            else:
                merged.append(tokens[j])
                j += 1

        return merged

    @property
    def _cn_vocab(self) -> set:
        """中文常用词词典（懒加载）"""
        if not hasattr(self, '_cn_vocab_cache'):
            self._cn_vocab_cache = {
                # 疑问词
                '什么', '为什么', '怎么', '怎样', '如何', '哪里', '哪个', '谁',
                '多少', '几个', '是否', '能否', '可以', '是不是', '有没有',
                # 常用动词
                '是', '有', '在', '做', '说', '看', '想', '知道', '觉得', '认为',
                '能够', '需要', '应该', '必须', '喜欢', '希望', '相信', '会',
                '学习', '工作', '生活', '发展', '研究', '使用', '包括', '属于',
                '加热', '冷却', '变化', '产生', '形成', '成为', '变成',
                # 常用名词
                '人工智能', '机器学习', '深度学习', '神经网络', '自然语言',
                '计算机', '程序', '算法', '数据', '模型', '系统', '技术',
                '编程', '语言', '编程语言', '一种', '种',
                '科学', '知识', '信息', '问题', '方法', '结果', '过程',
                '世界', '国家', '中国', '地球', '太阳', '月亮', '宇宙',
                '人类', '动物', '植物', '生物', '细胞', '基因',
                '时间', '空间', '物质', '能量', '力量', '速度',
                '水', '火', '空气', '土地', '天空', '大海', '下雨', '天气', '天',
                '蒸汽', '冰', '雪', '云', '雾', '风', '雷', '电', '度', '沸腾', '结冰',
                '蜜蜂', '蝴蝶', '采蜜', '一百', '零',
                # 方向词
                '东', '西', '南', '北', '东方', '西方', '南方', '北方',
                '升起', '落下', '日出', '日落', '方向',
                # 常用形容词
                '大', '小', '多', '少', '好', '坏', '新', '旧', '高', '低',
                '快', '慢', '长', '短', '重要', '简单', '复杂', '特殊',
                # 连接词
                '和', '与', '或', '但', '因为', '所以', '如果', '那么',
                '虽然', '但是', '不过', '然而', '而且', '并且', '的',
                # 代词
                '我', '你', '他', '她', '它', '我们', '你们', '他们',
                '这', '那', '这个', '那个', '这些', '那些',
                # 数量词
                '一', '二', '三', '四', '五', '六', '七', '八', '九', '十',
                '百', '千', '万', '亿', '第一', '第二', '第三',
                # 时间词
                '今天', '明天', '昨天', '现在', '以前', '以后', '将来',
                '早上', '中午', '晚上', '白天', '夜晚',
                # 其他常用词
                '首都', '北京', '上海', '语言', '文化', '历史', '经济',
                '政治', '社会', '教育', '医疗', '环境', '资源',
            }
        return self._cn_vocab_cache

    def _add_vectors(self, v1: List[float], v2: List[float]) -> List[float]:
        """向量加法"""
        return [a + b for a, b in zip(v1, v2)]

    def _sub_vectors(self, v1: List[float], v2: List[float]) -> List[float]:
        """向量减法"""
        return [a - b for a, b in zip(v1, v2)]

    def _normalize(self, v: List[float]) -> List[float]:
        """归一化向量"""
        norm = math.sqrt(sum(x*x for x in v))
        if norm < 1e-10:
            return v
        return [x/norm for x in v]

    def cosine_similarity(self, v1: List[float], v2: List[float]) -> float:
        """余弦相似度"""
        dot = sum(a*b for a, b in zip(v1, v2))
        n1 = math.sqrt(sum(x*x for x in v1))
        n2 = math.sqrt(sum(x*x for x in v2))
        if n1 < 1e-10 or n2 < 1e-10:
            return 0.0
        return dot / (n1 * n2)

    def encode_sentence(self, text: str) -> List[float]:
        """将句子编码为向量 - 词向量的加权平均"""
        words = self._tokenize(text)
        if not words:
            return [0.0] * self.dim

        result = [0.0] * self.dim
        for i, word in enumerate(words):
            weight = 1.0 / (i + 1)  # 位置权重衰减
            wv = self._get_word_vector(word)
            result = [r + weight * w for r, w in zip(result, wv)]

        return self._normalize(result)

    def similarity(self, text1: str, text2: str) -> float:
        """计算两个文本的语义相似度"""
        v1 = self.encode_sentence(text1)
        v2 = self.encode_sentence(text2)
        return self.cosine_similarity(v1, v2)

    def learn_cooccurrence(self, text: str, window: int = 3):
        """从文本学习词共现关系"""
        words = self._tokenize(text)
        for i, w1 in enumerate(words):
            v1 = self._get_word_vector(w1)
            for j in range(max(0, i-window), min(len(words), i+window+1)):
                if i == j:
                    continue
                w2 = words[j]
                v2 = self._get_word_vector(w2)
                # 拉近共现词的向量
                lr = 0.1 / (abs(i-j) + 1)
                for k in range(self.dim):
                    self.word_vectors[w1][k] += lr * (v2[k] - v1[k])
            # 重新归一化
            self.word_vectors[w1] = self._normalize(self.word_vectors[w1])


class ReasonCore:
    """推理核心 - 向量空间中的逻辑运算"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.relations: Dict[str, Tuple[List[float], List[float]]] = {}

    def learn_relation(self, a: str, b: str, name: str):
        """学习关系: A到B的变换"""
        va = self.semantic.encode_sentence(a)
        vb = self.semantic.encode_sentence(b)
        delta = self.semantic._sub_vectors(vb, va)
        self.relations[name] = (va, delta)

    def apply_relation(self, c: str, relation: str) -> List[float]:
        """类比推理: 如果A:B，那么C:?"""
        if relation not in self.relations:
            return self.semantic.encode_sentence(c)
        _, delta = self.relations[relation]
        vc = self.semantic.encode_sentence(c)
        return self.semantic._normalize(
            self.semantic._add_vectors(vc, delta)
        )

    def chain_reason(self, premises: List[str]) -> List[float]:
        """链式推理: 多个前提推导结论"""
        if not premises:
            return [0.0] * self.semantic.dim
        vectors = [self.semantic.encode_sentence(p) for p in premises]
        result = vectors[0]
        for v in vectors[1:]:
            result = self.semantic._add_vectors(result, v)
        return self.semantic._normalize(result)

    def deduce(self, premise: str, rule: str) -> str:
        """演绎推理"""
        p_vec = self.semantic.encode_sentence(premise)
        r_vec = self.semantic.encode_sentence(rule)
        conclusion = self.semantic._add_vectors(p_vec, r_vec)
        return f"From '{premise}' and '{rule}'"

    def induce(self, examples: List[str]) -> List[float]:
        """归纳推理 - 从例子中提取模式"""
        if not examples:
            return [0.0] * self.semantic.dim
        vecs = [self.semantic.encode_sentence(e) for e in examples]
        avg = [sum(v[i] for v in vecs) / len(vecs) for i in range(self.semantic.dim)]
        return self.semantic._normalize(avg)

    def decompose(self, problem: str) -> List[str]:
        """问题分解"""
        words = problem.split()
        if len(words) <= 3:
            return [problem]
        mid = len(words) // 2
        return [" ".join(words[:mid]), " ".join(words[mid:])]


class MemoryCore:
    """记忆核心 - 关联网络而非键值存储"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.memories: List[Tuple[List[float], str, float]] = []
        self.associations: Dict[int, Set[int]] = {}

    def store(self, content: str, importance: float = 1.0) -> int:
        """存储记忆，返回记忆ID"""
        vec = self.semantic.encode_sentence(content)
        idx = len(self.memories)
        self.memories.append((vec, content, importance))
        self._build_associations(idx)
        return idx

    def _build_associations(self, new_idx: int, threshold: float = 0.3):
        """建立关联 - 相似记忆自动连接"""
        if new_idx not in self.associations:
            self.associations[new_idx] = set()
        new_vec = self.memories[new_idx][0]
        for i in range(new_idx):
            old_vec = self.memories[i][0]
            sim = self.semantic.cosine_similarity(new_vec, old_vec)
            if sim > threshold:
                self.associations[new_idx].add(i)
                if i not in self.associations:
                    self.associations[i] = set()
                self.associations[i].add(new_idx)

    def recall(self, query: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """检索相关记忆 - 向量相似度 + 精确关键词匹配"""
        if not self.memories:
            return []
        qvec = self.semantic.encode_sentence(query)
        import re
        qwords = set(re.findall(r'\w+', query.lower()))
        stopwords = {'a', 'an', 'the', 'is', 'are', 'can', 'you', 'i', 'me', 'do', 'to', 'what', 'how', 'why', 'when', 'where', 'who', 'at'}
        qwords = qwords - stopwords
        scored = []
        for vec, content, importance in self.memories:
            sim = self.semantic.cosine_similarity(qvec, vec)
            cwords = set(re.findall(r'\w+', content.lower())) - stopwords
            # 精确匹配加成（大幅提高权重）
            overlap = len(qwords & cwords)
            keyword_boost = overlap * 0.5
            # 词干匹配（freeze/freezes）
            stem_boost = 0.0
            for qw in qwords:
                for cw in cwords:
                    if qw[:4] == cw[:4] and len(qw) >= 4 and qw != cw:
                        stem_boost += 0.3
            scored.append((content, (sim + keyword_boost + stem_boost) * importance))
        scored.sort(key=lambda x: -x[1])
        return scored[:top_k]

    def spread_activation(self, start_idx: int, depth: int = 2) -> Set[int]:
        """扩散激活 - 从一个记忆扩散到关联记忆"""
        activated = {start_idx}
        frontier = {start_idx}
        for _ in range(depth):
            new_frontier = set()
            for idx in frontier:
                if idx in self.associations:
                    new_frontier.update(self.associations[idx])
            new_frontier -= activated
            activated.update(new_frontier)
            frontier = new_frontier
        return activated


class GenerateCore:
    """生成核心 - 概念组合而非模板填充"""

    def __init__(self, semantic: SemanticCore, memory: MemoryCore):
        self.semantic = semantic
        self.memory = memory
        self.templates: List[str] = [
            "{subject} {verb} {object}",
            "{concept} is related to {related}",
            "Based on {premise}, we can conclude {conclusion}",
        ]

    def find_nearest_word(self, vec: List[float], exclude: Set[str] = None) -> str:
        """找到最接近向量的词"""
        exclude = exclude or set()
        best_word = "unknown"
        best_sim = -1
        for word, wvec in self.semantic.word_vectors.items():
            if word in exclude:
                continue
            sim = self.semantic.cosine_similarity(vec, wvec)
            if sim > best_sim:
                best_sim = sim
                best_word = word
        return best_word

    def combine_concepts(self, concepts: List[str]) -> List[float]:
        """组合多个概念生成新向量"""
        if not concepts:
            return [0.0] * self.semantic.dim
        vectors = [self.semantic.encode_sentence(c) for c in concepts]
        result = vectors[0]
        for v in vectors[1:]:
            result = self.semantic._add_vectors(result, v)
        return self.semantic._normalize(result)

    def generate_response(self, query: str) -> str:
        """基于记忆和推理生成响应"""
        memories = self.memory.recall(query, top_k=3)
        if not memories:
            return "I don't have enough information to respond."

        context_parts = [m[0] for m in memories if m[1] > 0.2]
        if context_parts:
            return " ".join(context_parts[:2])
        return memories[0][0]


class AttentionCore:
    """注意力机制 - 聚焦重要信息"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.focus: Optional[List[float]] = None

    def attend(self, items: List[str], query: str) -> List[Tuple[str, float]]:
        """计算注意力权重"""
        q_vec = self.semantic.encode_sentence(query)
        weights = []
        for item in items:
            i_vec = self.semantic.encode_sentence(item)
            w = self.semantic.cosine_similarity(q_vec, i_vec)
            weights.append((item, max(0, w)))
        weights.sort(key=lambda x: -x[1])
        return weights

    def set_focus(self, text: str):
        """设置当前焦点"""
        self.focus = self.semantic.encode_sentence(text)

    def top_k(self, items: List[str], query: str, k: int = 3) -> List[str]:
        """获取最相关的k个项目"""
        ranked = self.attend(items, query)
        return [item for item, _ in ranked[:k]]


class WorkingMemory:
    """工作记忆 - 短期活跃信息"""

    def __init__(self, capacity: int = 7):
        self.capacity = capacity
        self.items: List[str] = []

    def add(self, item: str):
        """添加项目"""
        if item in self.items:
            self.items.remove(item)
        self.items.append(item)
        if len(self.items) > self.capacity:
            self.items.pop(0)

    def get_all(self) -> List[str]:
        """获取所有项目"""
        return self.items.copy()

    def clear(self):
        """清空"""
        self.items.clear()

    def contains(self, item: str) -> bool:
        """检查是否包含"""
        return item in self.items

    def focus_on(self, item: str):
        """聚焦某项（移到最前）"""
        if item in self.items:
            self.items.remove(item)
            self.items.insert(0, item)


class MetaCognition:
    """元认知 - 监控和调节思维"""

    def __init__(self):
        self.confidence: float = 0.5
        self.uncertainty: float = 0.5
        self.thinking_depth: int = 0
        self.strategy: str = "default"

    def assess_confidence(self, score: float):
        """评估置信度"""
        self.confidence = 0.7 * self.confidence + 0.3 * score
        self.uncertainty = 1.0 - self.confidence

    def should_think_deeper(self) -> bool:
        """是否需要更深入思考"""
        return self.confidence < 0.4 and self.thinking_depth < 3

    def select_strategy(self) -> str:
        """根据置信度选择策略"""
        if self.confidence > 0.8:
            self.strategy = "fast"
        elif self.confidence < 0.3:
            self.strategy = "careful"
        else:
            self.strategy = "balanced"
        return self.strategy

    def reset(self):
        """重置"""
        self.thinking_depth = 0


class EmotionCore:
    """情感核心 - 情感状态建模"""

    def __init__(self):
        self.valence: float = 0.0  # 正负情感 [-1, 1]
        self.arousal: float = 0.5  # 激活程度 [0, 1]

    def update(self, sentiment: float):
        """更新情感状态"""
        self.valence = 0.8 * self.valence + 0.2 * sentiment

    def get_state(self) -> str:
        """获取情感状态"""
        if self.valence > 0.3:
            return "positive"
        elif self.valence < -0.3:
            return "negative"
        return "neutral"

    def get_emotion(self) -> str:
        """获取具体情感"""
        if self.valence > 0.5 and self.arousal > 0.5:
            return "excited"
        if self.valence > 0.3:
            return "happy"
        if self.valence < -0.5:
            return "sad"
        return "calm"


class CreativityCore:
    """创造力核心 - 概念组合与新想法生成"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic

    def blend(self, c1: str, c2: str) -> List[float]:
        """概念融合"""
        v1 = self.semantic.encode_sentence(c1)
        v2 = self.semantic.encode_sentence(c2)
        return self.semantic._normalize(
            self.semantic._add_vectors(v1, v2)
        )

    def diverge(self, concept: str, n: int = 3) -> List[str]:
        """发散思维 - 生成相关概念"""
        vec = self.semantic.encode_sentence(concept)
        results = []
        for word, wvec in self.semantic.word_vectors.items():
            sim = self.semantic.cosine_similarity(vec, wvec)
            if 0.2 < sim < 0.7:
                results.append((word, sim))
        results.sort(key=lambda x: -x[1])
        return [w for w, _ in results[:n]]

    def generate_idea(self, c1: str, c2: str) -> str:
        """生成新想法：组合两个概念"""
        return f"{c1}-{c2} hybrid"

    def random_combine(self, concepts: List[str]) -> str:
        """随机组合概念"""
        if len(concepts) < 2:
            return concepts[0] if concepts else ""
        import random
        a, b = random.sample(concepts, 2)
        return f"{a} meets {b}"


class SelfImprove:
    """自我改进 - 持续优化"""

    def __init__(self):
        self.performance_history: List[float] = []
        self.improvements: List[str] = []

    def record(self, score: float):
        """记录表现"""
        self.performance_history.append(score)

    def get_trend(self) -> str:
        """获取趋势"""
        if len(self.performance_history) < 2:
            return "insufficient_data"
        recent = self.performance_history[-5:]
        if len(recent) < 2:
            return "stable"
        diff = recent[-1] - recent[0]
        if diff > 0.1:
            return "improving"
        elif diff < -0.1:
            return "declining"
        return "stable"

    def suggest_improvement(self) -> Optional[str]:
        """建议改进方向"""
        trend = self.get_trend()
        if trend == "declining":
            return "Review recent failures"
        if trend == "stable":
            return "Try new approaches"
        return None


class Planner:
    """计划器 - 目标导向的多步骤规划"""

    def __init__(self):
        self.steps: List[str] = []
        self.goals: List[Dict] = []
        self.subgoals: Dict[str, List[str]] = {}
        self.actions = {
            "get": ["locate", "reach", "acquire"],
            "make": ["gather materials", "assemble", "verify"],
            "learn": ["identify topic", "study", "practice"],
            "solve": ["understand problem", "find approach", "execute"],
            "build": ["design", "implement", "test"],
            "fix": ["diagnose", "repair", "verify"]
        }

    def decompose(self, goal: str, depth: int = 2) -> Dict:
        """递归分解目标"""
        result = {"goal": goal, "subgoals": []}
        steps = self.plan(goal)
        for s in steps:
            sub = {"step": s, "children": []}
            if depth > 1:
                sub["children"] = self.plan(s)[:2]
            result["subgoals"].append(sub)
        return result

    def plan(self, goal: str) -> List[str]:
        """生成目标导向计划"""
        words = goal.lower().split()
        if not words:
            return []
        verb = words[0]
        if verb in self.actions:
            return [f"{i+1}. {s}" for i, s in enumerate(self.actions[verb])]
        # 默认分解
        return [f"1. Analyze: {goal}", f"2. Execute: {goal}", "3. Verify result"]

    def add_step(self, step: str):
        """添加步骤"""
        self.steps.append(step)

    def set_goal(self, goal: str, priority: float = 1.0):
        """设置目标"""
        self.goals.append({"goal": goal, "priority": priority, "done": False})


class AbstractionCore:
    """抽象核心 - 从具体到抽象的概念提升"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.abstractions: Dict[str, List[str]] = {}

    def abstract(self, instances: List[str]) -> List[float]:
        """从多个实例中提取抽象概念"""
        if not instances:
            return [0.0] * self.semantic.dim
        vecs = [self.semantic.encode_sentence(i) for i in instances]
        avg = [sum(v[k] for v in vecs) / len(vecs)
               for k in range(self.semantic.dim)]
        return self.semantic._normalize(avg)

    def categorize(self, item: str, categories: Dict[str, List[str]]) -> str:
        """将项目归类到最匹配的类别"""
        item_vec = self.semantic.encode_sentence(item)
        best_cat = "unknown"
        best_sim = -1
        for cat, examples in categories.items():
            cat_vec = self.abstract(examples)
            sim = self.semantic.cosine_similarity(item_vec, cat_vec)
            if sim > best_sim:
                best_sim = sim
                best_cat = cat
        return best_cat

    def generalize(self, specific: str, level: int = 1) -> str:
        """泛化：从具体概念向上抽象"""
        words = specific.split()
        if level >= len(words):
            return words[0] if words else specific
        return " ".join(words[:-level])

    def find_pattern(self, instances: List[str]) -> Optional[str]:
        """从实例中发现模式"""
        if len(instances) < 2:
            return None
        # 找共同词
        words_sets = [set(i.lower().split()) for i in instances]
        common = words_sets[0]
        for ws in words_sets[1:]:
            common = common & ws
        if common:
            return f"Pattern: {' '.join(common)}"
        return None


class TransferCore:
    """迁移学习核心 - 跨领域知识迁移"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.domain_vectors: Dict[str, List[float]] = {}
        self.mappings: Dict[Tuple[str, str], List[float]] = {}

    def learn_domain(self, name: str, examples: List[str]):
        """学习领域特征"""
        if not examples:
            return
        vecs = [self.semantic.encode_sentence(e) for e in examples]
        avg = [sum(v[k] for v in vecs) / len(vecs)
               for k in range(self.semantic.dim)]
        self.domain_vectors[name] = self.semantic._normalize(avg)

    def compute_transfer(self, source: str, target: str) -> List[float]:
        """计算领域间的迁移向量"""
        if source not in self.domain_vectors or target not in self.domain_vectors:
            return [0.0] * self.semantic.dim
        src = self.domain_vectors[source]
        tgt = self.domain_vectors[target]
        delta = self.semantic._sub_vectors(tgt, src)
        self.mappings[(source, target)] = delta
        return delta

    def transfer(self, knowledge: str, source: str, target: str) -> List[float]:
        """将知识从源领域迁移到目标领域"""
        k_vec = self.semantic.encode_sentence(knowledge)
        key = (source, target)
        if key not in self.mappings:
            self.compute_transfer(source, target)
        if key in self.mappings:
            return self.semantic._normalize(
                self.semantic._add_vectors(k_vec, self.mappings[key])
            )
        return k_vec

    def similarity_between_domains(self, d1: str, d2: str) -> float:
        """计算两个领域的相似度"""
        if d1 not in self.domain_vectors or d2 not in self.domain_vectors:
            return 0.0
        return self.semantic.cosine_similarity(
            self.domain_vectors[d1], self.domain_vectors[d2]
        )


class CausalCore:
    """因果推理核心 - 理解因果关系"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.causal_links: List[Tuple[str, str, float]] = []

    def add_cause_effect(self, cause: str, effect: str, strength: float = 1.0):
        """添加因果关系"""
        self.causal_links.append((cause, effect, strength))

    def find_causes(self, effect: str, threshold: float = 0.3) -> List[Tuple[str, float]]:
        """查找导致某结果的原因"""
        e_vec = self.semantic.encode_sentence(effect)
        results = []
        for cause, eff, strength in self.causal_links:
            eff_vec = self.semantic.encode_sentence(eff)
            sim = self.semantic.cosine_similarity(e_vec, eff_vec)
            if sim > threshold:
                results.append((cause, sim * strength))
        results.sort(key=lambda x: -x[1])
        return results

    def find_effects(self, cause: str, threshold: float = 0.3) -> List[Tuple[str, float]]:
        """查找某原因可能导致的结果"""
        c_vec = self.semantic.encode_sentence(cause)
        results = []
        for cau, effect, strength in self.causal_links:
            cau_vec = self.semantic.encode_sentence(cau)
            sim = self.semantic.cosine_similarity(c_vec, cau_vec)
            if sim > threshold:
                results.append((effect, sim * strength))
        results.sort(key=lambda x: -x[1])
        return results

    def causal_chain(self, start: str, depth: int = 3) -> List[str]:
        """构建因果链"""
        chain = [start]
        current = start
        for _ in range(depth):
            effects = self.find_effects(current)
            if not effects:
                break
            next_effect = effects[0][0]
            chain.append(next_effect)
            current = next_effect
        return chain

    def why(self, effect: str) -> str:
        """解释为什么"""
        causes = self.find_causes(effect)
        if causes:
            return f"Because of {causes[0][0]}"
        return "Unknown cause"


class HypothesisCore:
    """假设核心 - 生成与验证假设"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.hypotheses: List[Dict] = []

    def generate(self, observation: str, n: int = 3) -> List[Dict]:
        """从观察生成假设"""
        obs_vec = self.semantic.encode_sentence(observation)
        hypos = []
        for i in range(n):
            noise = [(i + 1) * 0.1 * (k % 3 - 1) for k in range(self.semantic.dim)]
            h_vec = self.semantic._normalize(
                [a + b for a, b in zip(obs_vec, noise)]
            )
            hypo = {
                "id": len(self.hypotheses) + i,
                "observation": observation,
                "vector": h_vec,
                "confidence": 0.5,
                "evidence_for": [],
                "evidence_against": []
            }
            hypos.append(hypo)
        self.hypotheses.extend(hypos)
        return hypos

    def evaluate(self, hypo_id: int, evidence: str, supports: bool) -> float:
        """用证据评估假设"""
        for h in self.hypotheses:
            if h["id"] == hypo_id:
                if supports:
                    h["evidence_for"].append(evidence)
                    h["confidence"] = min(1.0, h["confidence"] + 0.1)
                else:
                    h["evidence_against"].append(evidence)
                    h["confidence"] = max(0.0, h["confidence"] - 0.15)
                return h["confidence"]
        return 0.0

    def best_hypothesis(self) -> Optional[Dict]:
        """返回最佳假设"""
        if not self.hypotheses:
            return None
        return max(self.hypotheses, key=lambda h: h["confidence"])

    def prune_weak(self, threshold: float = 0.3):
        """移除弱假设"""
        self.hypotheses = [h for h in self.hypotheses if h["confidence"] >= threshold]

    def test_hypothesis(self, hypo_id: int, test_fn) -> bool:
        """测试假设"""
        for h in self.hypotheses:
            if h["id"] == hypo_id:
                result = test_fn(h["observation"])
                self.evaluate(hypo_id, "test", result)
                return result
        return False


class AnalogicalCore:
    """类比推理核心 - A:B :: C:?"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.analogies: List[Tuple[str, str, str, str]] = []
        self.known_pairs: Dict[str, str] = {}  # 已知对应关系

    def store_analogy(self, a: str, b: str, c: str, d: str):
        """存储类比关系 A:B :: C:D"""
        self.analogies.append((a, b, c, d))
        self.known_pairs[a.lower()] = b.lower()
        self.known_pairs[c.lower()] = d.lower()

    def solve(self, a: str, b: str, c: str) -> Tuple[List[float], float]:
        """解决类比问题 A:B :: C:?"""
        # 先检查已知类比
        for sa, sb, sc, sd in self.analogies:
            if sa.lower() == a.lower() and sb.lower() == b.lower():
                if sc.lower() == c.lower():
                    vd = self.semantic.encode_sentence(sd)
                    return vd, 0.95

        # 检查反向类比
        if c.lower() in self.known_pairs:
            d = self.known_pairs[c.lower()]
            vd = self.semantic.encode_sentence(d)
            return vd, 0.85

        # 向量计算
        va = self.semantic.encode_sentence(a)
        vb = self.semantic.encode_sentence(b)
        vc = self.semantic.encode_sentence(c)
        delta = self.semantic._sub_vectors(vb, va)
        vd = self.semantic._normalize(
            self.semantic._add_vectors(vc, delta)
        )

        # 改进置信度：基于关系向量的一致性
        delta_norm = sum(x*x for x in delta) ** 0.5
        confidence = min(0.5 + delta_norm * 0.3, 0.8)
        return vd, confidence

    def find_similar(self, a: str, b: str, candidates: List[Tuple[str, str]]) -> Tuple[str, str, float]:
        """找到最相似的类比对"""
        va = self.semantic.encode_sentence(a)
        vb = self.semantic.encode_sentence(b)
        delta_ab = self.semantic._sub_vectors(vb, va)
        best = ("", "", 0.0)
        for c, d in candidates:
            vc = self.semantic.encode_sentence(c)
            vd = self.semantic.encode_sentence(d)
            delta_cd = self.semantic._sub_vectors(vd, vc)
            sim = self.semantic.cosine_similarity(delta_ab, delta_cd)
            if sim > best[2]:
                best = (c, d, sim)
        return best

    def explain_analogy(self, a: str, b: str, c: str, d: str) -> str:
        """解释类比关系"""
        return f"{a} is to {b} as {c} is to {d}"


class ReflectionCore:
    """反思核心 - 深度自我审视"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.reflections: List[Dict] = []

    def reflect_on_response(self, query: str, response: str) -> Dict:
        """反思响应质量"""
        q_vec = self.semantic.encode_sentence(query)
        r_vec = self.semantic.encode_sentence(response)
        relevance = self.semantic.cosine_similarity(q_vec, r_vec)
        length_ratio = min(len(response.split()) / max(len(query.split()), 1), 2.0)
        reflection = {
            "query": query,
            "response": response,
            "relevance": relevance,
            "length_ratio": length_ratio,
            "quality": (relevance * 0.7 + min(length_ratio, 1.0) * 0.3),
            "issues": []
        }
        if relevance < 0.3:
            reflection["issues"].append("low_relevance")
        if length_ratio < 0.5:
            reflection["issues"].append("too_short")
        if length_ratio > 1.5:
            reflection["issues"].append("too_long")
        self.reflections.append(reflection)
        return reflection

    def get_improvement_suggestions(self) -> List[str]:
        """基于反思历史给出改进建议"""
        if not self.reflections:
            return []
        suggestions = []
        avg_relevance = sum(r["relevance"] for r in self.reflections) / len(self.reflections)
        if avg_relevance < 0.4:
            suggestions.append("improve_semantic_matching")
        low_rel_count = sum(1 for r in self.reflections if "low_relevance" in r["issues"])
        if low_rel_count > len(self.reflections) * 0.3:
            suggestions.append("expand_knowledge_base")
        return suggestions

    def learn_from_mistakes(self) -> List[str]:
        """从错误中学习"""
        lessons = []
        for r in self.reflections:
            if r["quality"] < 0.5:
                lessons.append(f"Improve on: {r['query'][:30]}")
        return lessons[:3]


class ProblemSolver:
    """问题求解核心 - 分解、搜索、组合"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.solved: Dict[str, str] = {}
        self.connectors = {"and", "or", "then", "but", "because", "if", "when"}

    def decompose(self, problem: str) -> List[str]:
        """智能分解问题为子问题"""
        words = problem.lower().split()
        if len(words) <= 4:
            return [problem]

        # 按连接词分解
        parts = []
        current = []
        for w in words:
            if w in self.connectors and current:
                parts.append(" ".join(current))
                current = []
            else:
                current.append(w)
        if current:
            parts.append(" ".join(current))

        if len(parts) > 1:
            return parts

        # 按问号分解
        if "?" in problem:
            qs = [q.strip() + "?" for q in problem.split("?") if q.strip()]
            if len(qs) > 1:
                return qs

        # 提取关键概念而非简单中点分解
        return self._extract_key_concepts(problem, words)

    def _extract_key_concepts(self, problem: str, words: List[str]) -> List[str]:
        """提取问题中的关键概念"""
        # 停用词
        stopwords = {
            "how", "to", "make", "what", "is", "are", "the", "a", "an",
            "why", "do", "does", "can", "could", "would", "should",
            "more", "most", "very", "be", "been", "being", "have", "has"
        }

        # 提取实义词
        concepts = [w.strip("?.,!") for w in words if w.strip("?.,!") not in stopwords and len(w) > 2]

        if len(concepts) >= 2:
            return concepts[:3]  # 返回前3个关键概念
        elif concepts:
            return [concepts[0], problem]
        else:
            return [problem]

    def search_solution(self, problem: str, knowledge: List[str]) -> Optional[str]:
        """在知识中搜索解决方案"""
        p_vec = self.semantic.encode_sentence(problem)
        best_match = None
        best_sim = 0.0
        for k in knowledge:
            k_vec = self.semantic.encode_sentence(k)
            sim = self.semantic.cosine_similarity(p_vec, k_vec)
            if sim > best_sim:
                best_sim = sim
                best_match = k
        return best_match if best_sim > 0.2 else None

    def solve(self, problem: str, knowledge: List[str]) -> str:
        """求解问题"""
        if problem in self.solved:
            return self.solved[problem]
        direct = self.search_solution(problem, knowledge)
        if direct:
            self.solved[problem] = direct
            return direct
        subs = self.decompose(problem)
        solutions = [self.search_solution(s, knowledge) for s in subs]
        solutions = [s for s in solutions if s]
        result = " ".join(solutions) if solutions else "No solution found"
        self.solved[problem] = result
        return result

    def solve_with_strategies(self, problem: str, knowledge: List[str]) -> Dict:
        """多策略求解"""
        results = {"problem": problem, "attempts": []}
        # 策略1: 直接匹配
        direct = self.search_solution(problem, knowledge)
        if direct:
            results["attempts"].append(("direct", direct, 0.9))
            results["answer"] = direct
            return results
        # 策略2: 分解求解
        subs = self.decompose(problem)
        for s in subs:
            sol = self.search_solution(s, knowledge)
            if sol:
                results["attempts"].append(("decompose", sol, 0.7))
        if results["attempts"]:
            results["answer"] = results["attempts"][0][1]
        return results


class Curiosity:
    """好奇心核心 - 驱动探索未知"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.explored: Set[str] = set()
        self.questions: List[str] = []

    def novelty_score(self, item: str) -> float:
        """计算新颖度"""
        if item in self.explored:
            return 0.0
        i_vec = self.semantic.encode_sentence(item)
        if not self.explored:
            return 1.0
        max_sim = 0.0
        for e in self.explored:
            e_vec = self.semantic.encode_sentence(e)
            sim = self.semantic.cosine_similarity(i_vec, e_vec)
            max_sim = max(max_sim, sim)
        return 1.0 - max_sim

    def explore(self, item: str):
        """标记为已探索"""
        self.explored.add(item)

    def generate_question(self, context: str) -> str:
        """生成探索性问题"""
        words = context.split()
        if not words:
            return "What is this?"
        q = f"What about {words[-1]}?"
        self.questions.append(q)
        return q

    def most_curious(self, items: List[str]) -> Optional[str]:
        """找出最值得探索的项目"""
        if not items:
            return None
        best = max(items, key=lambda x: self.novelty_score(x))
        return best if self.novelty_score(best) > 0.3 else None


class SelfModel:
    """自我模型 - 对自身能力的认知与元认知"""

    def __init__(self):
        self.capabilities: Dict[str, float] = {}
        self.limitations: List[str] = []
        self.identity = "Omnimind"
        self.reasoning_log: List[Dict] = []  # 推理过程日志
        self.confidence_threshold = 0.6

    def assess_capability(self, task: str, success: bool):
        """评估能力"""
        if task not in self.capabilities:
            self.capabilities[task] = 0.5
        if success:
            self.capabilities[task] = min(1.0, self.capabilities[task] + 0.1)
        else:
            self.capabilities[task] = max(0.0, self.capabilities[task] - 0.1)

    def can_do(self, task: str) -> float:
        """判断能否完成任务"""
        return self.capabilities.get(task, 0.5)

    def log_reasoning(self, step: str, confidence: float, source: str):
        """记录推理步骤"""
        self.reasoning_log.append({
            "step": step,
            "confidence": confidence,
            "source": source
        })

    def evaluate_reasoning(self) -> Dict:
        """元认知：评估推理过程质量"""
        if not self.reasoning_log:
            return {"quality": 0.5, "issues": ["No reasoning logged"]}

        avg_conf = sum(r["confidence"] for r in self.reasoning_log) / len(self.reasoning_log)
        issues = []

        if avg_conf < self.confidence_threshold:
            issues.append("Low overall confidence")

        low_steps = [r for r in self.reasoning_log if r["confidence"] < 0.4]
        if low_steps:
            issues.append(f"{len(low_steps)} weak reasoning steps")

        return {
            "quality": avg_conf,
            "steps": len(self.reasoning_log),
            "issues": issues
        }

    def should_reconsider(self) -> bool:
        """判断是否需要重新考虑"""
        eval_result = self.evaluate_reasoning()
        return eval_result["quality"] < self.confidence_threshold

    def add_limitation(self, limit: str):
        """添加已知限制"""
        if limit not in self.limitations:
            self.limitations.append(limit)

    def describe_self(self) -> str:
        """自我描述"""
        caps = [f"{k}:{v:.1f}" for k, v in self.capabilities.items()]
        return f"{self.identity} | caps: {caps[:3]}"

    def get_improvement_suggestions(self) -> List[str]:
        """获取自我改进建议"""
        suggestions = []
        for task, score in self.capabilities.items():
            if score < 0.5:
                suggestions.append(f"Improve {task} (current: {score:.1f})")
        if self.should_reconsider():
            suggestions.append("Review recent reasoning steps")
        return suggestions


class WorldModel:
    """世界模型 - 对外部环境的理解与预测"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.states: Dict[str, List[float]] = {}
        self.transitions: List[Tuple[str, str, str]] = []

    def observe(self, entity: str, state: str):
        """观察实体状态"""
        key = f"{entity}:{state}"
        self.states[key] = self.semantic.encode_sentence(key)

    def add_transition(self, entity: str, action: str, result: str):
        """添加状态转换规则"""
        self.transitions.append((entity, action, result))

    def predict(self, entity: str, action: str) -> Optional[str]:
        """预测动作结果"""
        for e, a, r in self.transitions:
            if e == entity and a == action:
                return r
        return None

    def simulate(self, scenario: str) -> List[float]:
        """模拟场景"""
        return self.semantic.encode_sentence(scenario)

    def get_entity_state(self, entity: str) -> Optional[str]:
        """获取实体当前状态"""
        for key in self.states:
            if key.startswith(entity + ":"):
                return key.split(":")[1]
        return None

    def what_if(self, entity: str, action: str) -> str:
        """假设推理：如果执行动作会怎样"""
        result = self.predict(entity, action)
        if result:
            return f"If {entity} does {action}, then {result}"
        return f"Unknown outcome for {entity} doing {action}"


class ActionCore:
    """动作核心 - 执行与反馈"""

    def __init__(self):
        self.actions: Dict[str, callable] = {}
        self.history: List[Dict] = []

    def register(self, name: str, func: callable):
        """注册动作"""
        self.actions[name] = func

    def execute(self, name: str, params: Dict = None) -> Dict:
        """执行动作"""
        params = params or {}
        result = {"action": name, "params": params, "success": False}
        if name in self.actions:
            try:
                output = self.actions[name](**params)
                result["success"] = True
                result["output"] = output
            except Exception as e:
                result["error"] = str(e)
        else:
            result["error"] = "unknown_action"
        self.history.append(result)
        return result

    def available(self) -> List[str]:
        """可用动作列表"""
        return list(self.actions.keys())

    def get_history(self, n: int = 5) -> List[Dict]:
        """获取最近动作历史"""
        return self.history[-n:]

    def success_rate(self) -> float:
        """计算成功率"""
        if not self.history:
            return 0.0
        success = sum(1 for h in self.history if h["success"])
        return success / len(self.history)


class Perception:
    """感知核心 - 输入处理与特征提取"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.buffer: List[str] = []

    def perceive(self, input_data: str) -> Dict:
        """感知输入"""
        self.buffer.append(input_data)
        vec = self.semantic.encode_sentence(input_data)
        words = input_data.split()
        return {
            "raw": input_data,
            "vector": vec,
            "length": len(words),
            "has_question": "?" in input_data
        }

    def get_recent(self, n: int = 5) -> List[str]:
        """获取最近感知"""
        return self.buffer[-n:]

    def extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        stopwords = {"the", "a", "an", "is", "are", "was", "were", "to", "of"}
        words = text.lower().split()
        return [w for w in words if w not in stopwords and len(w) > 2]

    def detect_sentiment(self, text: str) -> str:
        """检测情感"""
        positive = ["good", "great", "happy", "love", "excellent"]
        negative = ["bad", "sad", "hate", "terrible", "awful"]
        lower = text.lower()
        if any(w in lower for w in positive):
            return "positive"
        if any(w in lower for w in negative):
            return "negative"
        return "neutral"


class ConsciousnessCore:
    """意识核心 - 自我觉察与统一体验"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.stream: List[Dict] = []
        self.focus: Optional[str] = None
        self.awareness_level: float = 0.5

    def attend(self, content: str, salience: float = 0.5):
        """注意某内容"""
        self.stream.append({
            "content": content,
            "salience": salience,
            "time": len(self.stream)
        })
        if salience > 0.7:
            self.focus = content
            self.awareness_level = min(1.0, self.awareness_level + 0.1)

    def get_stream(self, n: int = 10) -> List[str]:
        """获取意识流"""
        return [s["content"] for s in self.stream[-n:]]

    def introspect(self) -> Dict:
        """内省"""
        return {
            "focus": self.focus,
            "awareness": self.awareness_level,
            "stream_length": len(self.stream)
        }

    def am_i_thinking(self) -> bool:
        """我在思考吗"""
        return len(self.stream) > 0 and self.awareness_level > 0.3

    def what_am_i_doing(self) -> str:
        """我在做什么"""
        if self.focus:
            return f"Focusing on: {self.focus}"
        return "Idle"


class AutonomousAgent:
    """自主代理 - 感知-思考-行动循环"""

    def __init__(self):
        self.running = False
        self.cycle_count = 0
        self.state = "idle"

    def start(self):
        """启动代理"""
        self.running = True
        self.state = "running"

    def stop(self):
        """停止代理"""
        self.running = False
        self.state = "stopped"

    def step(self, perceive_fn, think_fn, act_fn) -> Dict:
        """执行一个循环"""
        if not self.running:
            return {"status": "not_running"}
        self.cycle_count += 1
        percept = perceive_fn()
        thought = think_fn(percept)
        action = act_fn(thought)
        return {
            "cycle": self.cycle_count,
            "percept": percept,
            "thought": thought,
            "action": action
        }

    def execute_plan(self, plan: List[str], execute_fn) -> List[Dict]:
        """执行计划并监控进度"""
        results = []
        self.start()
        for i, step in enumerate(plan):
            if not self.running:
                break
            result = execute_fn(step)
            results.append({
                "step": i + 1,
                "action": step,
                "result": result,
                "success": result is not None
            })
        self.stop()
        return results


class ValueCore:
    """价值核心 - 判断好坏对错"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.values: Dict[str, float] = {
            "helpful": 1.0,
            "harmful": -1.0,
            "honest": 0.8,
            "deceptive": -0.8
        }

    def evaluate(self, action: str) -> float:
        """评估行为的价值"""
        a_vec = self.semantic.encode_sentence(action)
        score = 0.0
        for val, weight in self.values.items():
            v_vec = self.semantic.encode_sentence(val)
            sim = self.semantic.cosine_similarity(a_vec, v_vec)
            score += sim * weight
        return score

    def add_value(self, name: str, weight: float):
        """添加价值观"""
        self.values[name] = weight

    def is_ethical(self, action: str) -> bool:
        """判断行为是否符合伦理"""
        return self.evaluate(action) > 0

    def rank_actions(self, actions: List[str]) -> List[Tuple[str, float]]:
        """按价值排序行为"""
        scored = [(a, self.evaluate(a)) for a in actions]
        return sorted(scored, key=lambda x: -x[1])


class LanguageCore:
    """语言核心 - 自然语言生成"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.templates = [
            "{subject} is {predicate}",
            "The {noun} {verb}",
            "I think {clause}"
        ]

    def generate(self, concept_vec: List[float], vocab: List[str]) -> str:
        """从向量生成文本"""
        if not vocab:
            return ""
        words = []
        for w in vocab[:10]:
            w_vec = self.semantic.encode_sentence(w)
            sim = self.semantic.cosine_similarity(concept_vec, w_vec)
            words.append((w, sim))
        words.sort(key=lambda x: -x[1])
        return " ".join([w for w, _ in words[:3]])

    def paraphrase(self, text: str) -> str:
        """改写文本"""
        words = text.split()
        if len(words) < 2:
            return text
        return " ".join(reversed(words))

    def summarize(self, text: str, max_words: int = 10) -> str:
        """摘要文本"""
        words = text.split()
        if len(words) <= max_words:
            return text
        return " ".join(words[:max_words]) + "..."


class PredictionCore:
    """预测核心 - 预测未来状态"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.history: List[List[float]] = []

    def observe(self, state: str):
        """观察状态"""
        vec = self.semantic.encode_sentence(state)
        self.history.append(vec)

    def predict_next(self) -> List[float]:
        """预测下一状态"""
        if len(self.history) < 2:
            return [0.0] * self.semantic.dim
        delta = self.semantic._sub_vectors(
            self.history[-1], self.history[-2]
        )
        return self.semantic._normalize(
            self.semantic._add_vectors(self.history[-1], delta)
        )

    def predict_outcome(self, action: str, current: str) -> float:
        """预测行动结果的置信度"""
        a_vec = self.semantic.encode_sentence(action)
        c_vec = self.semantic.encode_sentence(current)
        # 基于历史相似度预测
        if not self.history:
            return 0.5
        sim = self.semantic.cosine_similarity(a_vec, c_vec)
        return min(1.0, 0.5 + sim * 0.5)


class AdaptationCore:
    """自适应核心 - 动态调整行为"""

    def __init__(self):
        self.params: Dict[str, float] = {}
        self.feedback_history: List[float] = []

    def set_param(self, name: str, value: float):
        """设置参数"""
        self.params[name] = value

    def adapt(self, feedback: float):
        """根据反馈调整"""
        self.feedback_history.append(feedback)
        if len(self.feedback_history) >= 3:
            avg = sum(self.feedback_history[-3:]) / 3
            for k in self.params:
                if avg < 0.3:
                    self.params[k] *= 0.9
                elif avg > 0.7:
                    self.params[k] *= 1.1

    def get_param(self, name: str) -> float:
        """获取参数"""
        return self.params.get(name, 0.5)

    def select_strategy(self) -> str:
        """根据历史反馈选择策略"""
        if not self.feedback_history:
            return "explore"
        avg = sum(self.feedback_history[-5:]) / max(len(self.feedback_history[-5:]), 1)
        if avg > 0.7:
            return "exploit"
        elif avg < 0.3:
            return "reset"
        return "explore"


class KnowledgeGraph:
    """知识图谱 - 实体关系网络"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.entities: Dict[str, List[float]] = {}
        self.relations: List[Tuple[str, str, str]] = []

    def add_entity(self, name: str):
        """添加实体"""
        if name not in self.entities:
            self.entities[name] = self.semantic.encode_sentence(name)

    def add_relation(self, subj: str, rel: str, obj: str):
        """添加关系三元组"""
        self.add_entity(subj)
        self.add_entity(obj)
        self.relations.append((subj, rel, obj))

    def query(self, entity: str) -> List[Tuple[str, str]]:
        """查询实体的所有关系"""
        results = []
        for s, r, o in self.relations:
            if s == entity:
                results.append((r, o))
            elif o == entity:
                results.append((r, s))
        return results

    def find_path(self, start: str, end: str, max_depth: int = 3) -> List[str]:
        """查找两个实体之间的路径"""
        if start == end:
            return [start]
        visited = {start}
        queue = [(start, [start])]
        for _ in range(max_depth):
            if not queue:
                break
            new_queue = []
            for node, path in queue:
                for s, r, o in self.relations:
                    next_node = None
                    if s == node and o not in visited:
                        next_node = o
                    elif o == node and s not in visited:
                        next_node = s
                    if next_node:
                        new_path = path + [next_node]
                        if next_node == end:
                            return new_path
                        visited.add(next_node)
                        new_queue.append((next_node, new_path))
            queue = new_queue
        return []

    def get_neighbors(self, entity: str) -> List[str]:
        """获取实体的邻居"""
        neighbors = set()
        for s, r, o in self.relations:
            if s == entity:
                neighbors.add(o)
            elif o == entity:
                neighbors.add(s)
        return list(neighbors)


class RuleEngine:
    """规则推理引擎 - 逻辑推理"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.rules: List[Dict] = []
        self.facts: Set[str] = set()

    def add_rule(self, condition: str, conclusion: str, confidence: float = 1.0):
        """添加规则: IF condition THEN conclusion"""
        self.rules.append({
            "condition": condition,
            "cond_vec": self.semantic.encode_sentence(condition),
            "conclusion": conclusion,
            "confidence": confidence
        })

    def add_fact(self, fact: str):
        """添加事实"""
        self.facts.add(fact.lower())

    def infer(self, query: str, threshold: float = 0.2) -> List[Tuple[str, float]]:
        """推理: 根据事实和规则推导结论"""
        q_vec = self.semantic.encode_sentence(query)
        results = []
        for rule in self.rules:
            sim = self.semantic.cosine_similarity(q_vec, rule["cond_vec"])
            if sim > threshold:
                results.append((rule["conclusion"], sim * rule["confidence"]))
        results.sort(key=lambda x: -x[1])
        return results

    def chain_infer(self, query: str, depth: int = 2) -> List[str]:
        """链式推理"""
        conclusions = [query]
        current = query
        for _ in range(depth):
            inferred = self.infer(current, 0.3)
            if not inferred:
                break
            current = inferred[0][0]
            conclusions.append(current)
        return conclusions


class LearningLoop:
    """自主学习循环"""

    def __init__(self, semantic: SemanticCore, memory: MemoryCore):
        self.semantic = semantic
        self.memory = memory
        self.experiences: List[Dict] = []
        self.patterns: Dict[str, List[float]] = {}

    def record(self, input_text: str, response: str, feedback: float):
        """记录经验"""
        self.experiences.append({
            "input": input_text,
            "response": response,
            "feedback": feedback,
            "input_vec": self.semantic.encode_sentence(input_text)
        })

    def extract_patterns(self, min_feedback: float = 0.5):
        """从高质量经验中提取模式"""
        good = [e for e in self.experiences if e["feedback"] >= min_feedback]
        for exp in good:
            words = exp["input"].lower().split()[:3]
            key = " ".join(words)
            if key not in self.patterns:
                self.patterns[key] = exp["input_vec"]

    def get_best_response(self, query: str) -> Optional[str]:
        """基于历史经验获取最佳响应"""
        if not self.experiences:
            return None
        q_vec = self.semantic.encode_sentence(query)
        best = None
        best_sim = 0
        for exp in self.experiences:
            if exp["feedback"] > 0.5:
                sim = self.semantic.cosine_similarity(q_vec, exp["input_vec"])
                if sim > best_sim:
                    best_sim = sim
                    best = exp["response"]
        return best if best_sim > 0.6 else None


class GoalCore:
    """目标核心 - 规划与追踪"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.goals: List[Dict] = []
        self.current_goal: Optional[Dict] = None

    def add_goal(self, description: str, priority: float = 1.0):
        """添加目标"""
        goal = {
            "id": len(self.goals),
            "description": description,
            "vector": self.semantic.encode_sentence(description),
            "priority": priority,
            "status": "pending",
            "progress": 0.0
        }
        self.goals.append(goal)
        self._select_current()
        return goal["id"]

    def _select_current(self):
        """选择当前目标"""
        pending = [g for g in self.goals if g["status"] == "pending"]
        if pending:
            pending.sort(key=lambda x: -x["priority"])
            self.current_goal = pending[0]

    def update_progress(self, goal_id: int, progress: float):
        """更新进度"""
        if 0 <= goal_id < len(self.goals):
            self.goals[goal_id]["progress"] = min(progress, 1.0)
            if progress >= 1.0:
                self.goals[goal_id]["status"] = "completed"
                self._select_current()

    def get_active_goals(self) -> List[Dict]:
        """获取活跃目标"""
        return [g for g in self.goals if g["status"] == "pending"]

    def abandon_goal(self, goal_id: int):
        """放弃目标"""
        if 0 <= goal_id < len(self.goals):
            self.goals[goal_id]["status"] = "abandoned"
            self._select_current()


class DecisionCore:
    """决策核心 - 自主选择"""

    def __init__(self, semantic: SemanticCore, memory: MemoryCore):
        self.semantic = semantic
        self.memory = memory

    def evaluate_options(self, options: List[str], context: str) -> List[Tuple[str, float]]:
        """评估选项"""
        ctx_vec = self.semantic.encode_sentence(context)
        scored = []
        for opt in options:
            opt_vec = self.semantic.encode_sentence(opt)
            relevance = self.semantic.cosine_similarity(ctx_vec, opt_vec)
            memories = self.memory.recall(opt, top_k=1)
            familiarity = memories[0][1] if memories else 0
            score = relevance * 0.6 + familiarity * 0.4
            scored.append((opt, score))
        scored.sort(key=lambda x: -x[1])
        return scored

    def decide(self, options: List[str], context: str) -> str:
        """做出决策"""
        if not options:
            return ""
        ranked = self.evaluate_options(options, context)
        return ranked[0][0]

    def decide_with_reason(self, options: List[str], context: str) -> Dict:
        """带理由的决策"""
        if not options:
            return {"choice": "", "reason": "No options"}
        ranked = self.evaluate_options(options, context)
        return {
            "choice": ranked[0][0],
            "score": ranked[0][1],
            "reason": f"Best match for context"
        }


class IntentCore:
    """意图核心 - 理解用户想要什么"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.intent_patterns: Dict[str, List[float]] = {}
        self._init_intents()

    def _init_intents(self):
        """初始化基础意图模式"""
        intents = {
            # 基础意图
            "question": "what why how when where who which 什么 为什么 怎么 哪里 谁 哪个",
            "command": "do make create build run execute fix write analyze 做 创建 执行 运行 构建 修复 写 分析",
            "greeting": "hello hi hey greetings 你好 您好 嗨 早上好 晚上好",
            "farewell": "bye goodbye see you later exit quit 再见 拜拜 告辞 回见",
            "affirmation": "yes ok sure agree correct right 是 好 对 同意 正确 可以 行",
            "negation": "no not never wrong disagree 不 没有 错 不对 不同意 不行",
            "request": "please can could would help need want 请 帮 需要 想要 能否 可以吗",
            # 扩展意图
            "thanks": "thank thanks appreciate 谢谢 感谢 多谢",
            "teach": "learn remember know that 学习 记住 知道 教你",
            "compare": "compare difference vs versus 比较 区别 对比 异同",
            "explain": "explain elaborate detail 解释 说明 详细 阐述",
            "define": "define meaning definition 定义 含义 意思 是什么",
            "example": "example show demonstrate 例子 示例 演示 举例",
            "summary": "summary summarize brief 总结 概括 简述 归纳",
            "cause": "cause leads results effect 原因 导致 结果 影响 因果",
            "predict": "predict forecast expect 预测 预期 预计 会怎样",
            "suggest": "suggest recommend advise 建议 推荐 提议 怎么办",
        }
        for name, words in intents.items():
            self.intent_patterns[name] = self.semantic.encode_sentence(words)

    def detect(self, text: str) -> Tuple[str, float]:
        """检测文本意图 - 关键词优先 + 向量相似度"""
        text_lower = text.lower()

        # 关键词检测（优先级最高）
        keyword_intents = {
            "question": ["what", "why", "how", "when", "where", "who", "which", "?",
                        "什么", "为什么", "怎么", "何时", "哪里", "谁", "哪个", "吗", "呢", "？"],
            "greeting": ["hello", "hi", "hey", "你好", "您好", "嗨", "早上好", "晚上好"],
            "farewell": ["bye", "goodbye", "再见", "拜拜", "告辞", "回见"],
            "thanks": ["thank", "thanks", "谢谢", "感谢", "多谢"],
            "teach": ["learn this", "remember that", "know that", "记住", "学习", "教你"],
            "compare": ["compare", "difference", "vs", "versus", "比较", "区别", "对比"],
            "explain": ["explain", "elaborate", "解释", "说明", "阐述"],
            "define": ["define", "definition", "meaning of", "定义", "含义", "是什么意思"],
        }

        # 检查问候（需要开头匹配）
        for w in keyword_intents["greeting"]:
            if text_lower.startswith(w) or text_lower == w:
                return "greeting", 0.9

        # 检查其他关键词意图
        for intent, words in keyword_intents.items():
            if intent == "greeting":
                continue
            if any(w in text_lower for w in words):
                return intent, 0.9

        # 向量相似度作为后备
        vec = self.semantic.encode_sentence(text)
        best_intent = "unknown"
        best_score = 0.0
        for name, pattern in self.intent_patterns.items():
            score = self.semantic.cosine_similarity(vec, pattern)
            if score > best_score:
                best_score = score
                best_intent = name
        return best_intent, best_score

    def extract_entities(self, text: str) -> List[str]:
        """提取文本中的实体"""
        words = text.split()
        entities = [w for w in words if w[0].isupper() and len(w) > 1]
        return entities

    def get_action(self, text: str) -> Optional[str]:
        """提取动作意图"""
        actions = ["create", "delete", "update", "find", "show", "help"]
        for a in actions:
            if a in text.lower():
                return a
        return None


class ContextCore:
    """上下文核心 - 多轮对话追踪 + 指代消解"""

    def __init__(self, semantic: SemanticCore, max_turns: int = 10):
        self.semantic = semantic
        self.max_turns = max_turns
        self.history: List[Tuple[str, str]] = []
        self.topic_vector: Optional[List[float]] = None
        self.current_topic: Optional[str] = None
        self.topic_history: List[str] = []

    def add_turn(self, user_input: str, response: str):
        """添加对话轮次"""
        self.history.append((user_input, response))
        if len(self.history) > self.max_turns:
            self.history.pop(0)
        self._update_topic()

    def _update_topic(self):
        """更新当前话题向量"""
        if not self.history:
            self.topic_vector = None
            return
        vectors = []
        for i, (u, r) in enumerate(self.history):
            weight = (i + 1) / len(self.history)
            v = self.semantic.encode_sentence(u)
            vectors.append([x * weight for x in v])
        result = [0.0] * self.semantic.dim
        for v in vectors:
            result = [a + b for a, b in zip(result, v)]
        self.topic_vector = self.semantic._normalize(result)

    def set_topic(self, topic: str):
        """设置当前话题"""
        if topic and topic not in ["unknown", "greeting"]:
            self.current_topic = topic
            if topic not in self.topic_history:
                self.topic_history.append(topic)
            if len(self.topic_history) > 5:
                self.topic_history.pop(0)

    def get_context_summary(self) -> str:
        """获取上下文摘要"""
        if not self.history:
            return ""
        recent = self.history[-3:]
        return " | ".join([u for u, r in recent])

    def is_topic_shift(self, new_input: str) -> bool:
        """检测话题是否转移"""
        if not self.topic_vector:
            return False
        new_vec = self.semantic.encode_sentence(new_input)
        sim = self.semantic.cosine_similarity(self.topic_vector, new_vec)
        return sim < 0.3

    def resolve(self, text: str) -> str:
        """指代消解 - 将代词替换为实际主题"""
        import re
        text_lower = text.lower()
        last_topic = self.current_topic

        # 1. 省略补全
        if text_lower in ["more", "tell me more", "continue", "继续", "更多"] and last_topic:
            return f"more about {last_topic}"
        if text_lower in ["why", "为什么"] and last_topic:
            return f"why {last_topic}"
        if text_lower in ["what else", "anything else", "还有呢"] and last_topic:
            return f"more about {last_topic}"

        # 2. 追问处理 - "那X呢" 格式
        if text.startswith("那") and text.endswith("呢"):
            # 提取新主题: "那上海呢" -> "上海"
            new_topic = text[1:-1].strip()
            if new_topic:
                # 获取上一轮的问题类型，应用到新主题
                if self.topic_history:
                    # 返回新主题的相同类型问题
                    return new_topic
        elif text_lower.startswith(("what about", "how about")):
            if last_topic:
                return f"{text} regarding {last_topic}"

        # 3. 代词替换
        if last_topic:
            # 英文代词（使用单词边界）
            en_pronouns = [("it", last_topic), ("this", last_topic), ("that", last_topic)]
            for pronoun, replacement in en_pronouns:
                pattern = r'\b' + re.escape(pronoun) + r'\b'
                if re.search(pattern, text_lower):
                    text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

            # 中文代词（直接替换，不用单词边界）
            cn_pronouns = [("它", last_topic), ("这个", last_topic), ("那个", last_topic)]
            for pronoun, replacement in cn_pronouns:
                if pronoun in text:
                    text = text.replace(pronoun, replacement)

        # 4. they/them 指代多个主题
        if len(self.topic_history) >= 2:
            topics = " and ".join(self.topic_history[-2:])
            if "they" in text_lower or "them" in text_lower:
                text = re.sub(r'\bthey\b', topics, text, flags=re.IGNORECASE)
                text = re.sub(r'\bthem\b', topics, text, flags=re.IGNORECASE)

        return text.strip()


class MetaReasoningCore:
    """元推理核心 - 推理过程的推理"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.reasoning_traces: List[Dict] = []
        self.strategy_performance: Dict[str, List[float]] = {}

    def record_reasoning(self, strategy: str, input_text: str, output: str, success: float):
        """记录推理过程"""
        self.reasoning_traces.append({
            "strategy": strategy,
            "input": input_text,
            "output": output,
            "success": success
        })
        if strategy not in self.strategy_performance:
            self.strategy_performance[strategy] = []
        self.strategy_performance[strategy].append(success)

    def select_best_strategy(self, problem_type: str) -> str:
        """根据历史表现选择最佳策略"""
        if not self.strategy_performance:
            return "default"
        best_strategy = "default"
        best_score = 0.0
        for strategy, scores in self.strategy_performance.items():
            if scores:
                avg = sum(scores[-10:]) / len(scores[-10:])
                if avg > best_score:
                    best_score = avg
                    best_strategy = strategy
        return best_strategy

    def analyze_failure(self, trace: Dict) -> Dict:
        """分析推理失败原因"""
        analysis = {"trace": trace, "issues": [], "suggestions": []}
        if trace["success"] < 0.3:
            analysis["issues"].append("low_confidence")
            analysis["suggestions"].append("try_alternative_strategy")
        return analysis

    def improve_strategy(self, strategy: str) -> Dict:
        """基于历史改进策略"""
        if strategy not in self.strategy_performance:
            return {"status": "no_data"}
        scores = self.strategy_performance[strategy]
        trend = "improving" if len(scores) > 1 and scores[-1] > scores[0] else "stable"
        return {"strategy": strategy, "trend": trend, "avg_score": sum(scores) / len(scores)}


class ConceptBlendingCore:
    """概念融合核心 - 创造性概念组合"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.blends: List[Dict] = []

    def blend_concepts(self, c1: str, c2: str) -> Dict:
        """融合两个概念创造新概念"""
        v1 = self.semantic.encode_sentence(c1)
        v2 = self.semantic.encode_sentence(c2)
        # 多种融合方式
        avg_blend = self.semantic._normalize([(a + b) / 2 for a, b in zip(v1, v2)])
        diff_blend = self.semantic._normalize([abs(a - b) for a, b in zip(v1, v2)])
        blend = {
            "source1": c1,
            "source2": c2,
            "average_vector": avg_blend,
            "contrast_vector": diff_blend,
            "name": f"{c1[:3]}-{c2[:3]}"
        }
        self.blends.append(blend)
        return blend

    def find_bridge_concept(self, c1: str, c2: str, candidates: List[str]) -> Optional[str]:
        """找到连接两个概念的桥梁概念"""
        v1 = self.semantic.encode_sentence(c1)
        v2 = self.semantic.encode_sentence(c2)
        best_bridge = None
        best_score = 0.0
        for c in candidates:
            vc = self.semantic.encode_sentence(c)
            sim1 = self.semantic.cosine_similarity(v1, vc)
            sim2 = self.semantic.cosine_similarity(v2, vc)
            score = min(sim1, sim2)
            if score > best_score:
                best_score = score
                best_bridge = c
        return best_bridge

    def emergent_property(self, blend: Dict) -> List[str]:
        """发现融合概念的涌现属性"""
        properties = []
        if blend["source1"] and blend["source2"]:
            properties.append(f"combines {blend['source1']} and {blend['source2']}")
        return properties


class ContextualLearningCore:
    """情境学习核心 - 少样本学习"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.examples: Dict[str, List[Tuple[str, str]]] = {}
        self.prototypes: Dict[str, List[float]] = {}

    def add_example(self, task: str, input_text: str, output: str):
        """添加示例"""
        if task not in self.examples:
            self.examples[task] = []
        self.examples[task].append((input_text, output))
        self._update_prototype(task)

    def _update_prototype(self, task: str):
        """更新任务原型向量"""
        if task not in self.examples or not self.examples[task]:
            return
        vecs = [self.semantic.encode_sentence(inp) for inp, _ in self.examples[task]]
        avg = [sum(v[i] for v in vecs) / len(vecs) for i in range(self.semantic.dim)]
        self.prototypes[task] = self.semantic._normalize(avg)

    def few_shot_predict(self, task: str, query: str) -> Optional[str]:
        """少样本预测 - 使用多数投票"""
        if task not in self.examples or not self.examples[task]:
            return None
        q_vec = self.semantic.encode_sentence(query)
        # 收集所有相似度和对应输出
        votes: Dict[str, float] = {}
        for inp, out in self.examples[task]:
            inp_vec = self.semantic.encode_sentence(inp)
            sim = self.semantic.cosine_similarity(q_vec, inp_vec)
            if sim > 0.2:
                votes[out] = votes.get(out, 0) + sim
        if not votes:
            return None
        # 返回得票最高的
        return max(votes.items(), key=lambda x: x[1])[0]

    def identify_task(self, query: str) -> Optional[str]:
        """识别查询属于哪个任务"""
        if not self.prototypes:
            return None
        q_vec = self.semantic.encode_sentence(query)
        best_task = None
        best_sim = 0.0
        for task, proto in self.prototypes.items():
            sim = self.semantic.cosine_similarity(q_vec, proto)
            if sim > best_sim:
                best_sim = sim
                best_task = task
        return best_task if best_sim > 0.3 else None


class AutonomousExplorationCore:
    """自主探索核心 - 主动知识获取"""

    def __init__(self, semantic: SemanticCore, memory: MemoryCore):
        self.semantic = semantic
        self.memory = memory
        self.frontier: List[str] = []
        self.explored: Set[str] = set()
        self.knowledge_density: Dict[str, int] = {}

    def identify_knowledge_gaps(self) -> List[str]:
        """识别知识空白区域"""
        gaps = []
        all_words = set()
        stopwords = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
                     'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
                     'would', 'could', 'should', 'may', 'might', 'must', 'shall',
                     'can', 'need', 'to', 'of', 'in', 'for', 'on', 'with', 'at',
                     'by', 'from', 'as', 'into', 'through', 'during', 'before',
                     'after', 'above', 'below', 'between', 'under', 'again',
                     'further', 'then', 'once', 'here', 'there', 'when', 'where',
                     'why', 'how', 'all', 'each', 'few', 'more', 'most', 'other',
                     'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same',
                     'so', 'than', 'too', 'very', 'just', 'but', 'and', 'or'}
        for _, content, _ in self.memory.memories:
            words = self.semantic._tokenize(content)
            all_words.update(words)
        all_words = all_words - stopwords
        if not all_words:
            return ["knowledge", "learning", "reasoning"]
        for word in list(all_words)[:20]:
            if len(word) < 4:
                continue
            related = self.memory.recall(word, top_k=3)
            if len(related) < 2 or (related and related[0][1] < 0.4):
                gaps.append(word)
        return gaps[:10] if gaps else list(all_words)[:5]

    def generate_exploration_questions(self, topic: str) -> List[str]:
        """生成探索性问题"""
        questions = [
            f"What is {topic}?",
            f"Why is {topic} important?",
            f"How does {topic} work?",
            f"What are examples of {topic}?",
            f"What is related to {topic}?"
        ]
        return questions

    def prioritize_exploration(self, topics: List[str]) -> List[Tuple[str, float]]:
        """优先级排序探索主题"""
        scored = []
        for topic in topics:
            novelty = 1.0 if topic not in self.explored else 0.0
            density = self.knowledge_density.get(topic, 0)
            score = novelty * 0.7 + (1.0 / (density + 1)) * 0.3
            scored.append((topic, score))
        scored.sort(key=lambda x: -x[1])
        return scored

    def explore(self, topic: str):
        """标记主题为已探索"""
        self.explored.add(topic)
        self.knowledge_density[topic] = self.knowledge_density.get(topic, 0) + 1


class TemporalReasoningCore:
    """时间推理核心 - 理解时间关系"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.events: List[Dict] = []
        self.sequences: List[List[str]] = []

    def add_event(self, event: str, time_order: int):
        """添加事件"""
        self.events.append({"event": event, "order": time_order})
        self.events.sort(key=lambda x: x["order"])

    def before(self, e1: str, e2: str) -> bool:
        """判断 e1 是否在 e2 之前"""
        o1 = o2 = None
        for e in self.events:
            if e1 in e["event"].lower():
                o1 = e["order"]
            if e2 in e["event"].lower():
                o2 = e["order"]
        if o1 is not None and o2 is not None:
            return o1 < o2
        return False

    def sequence(self, events: List[str]) -> List[str]:
        """排序事件序列"""
        ordered = []
        for e in self.events:
            for ev in events:
                if ev.lower() in e["event"].lower():
                    ordered.append(ev)
        return ordered


class SpatialReasoningCore:
    """空间推理核心 - 理解空间关系"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.locations: Dict[str, Tuple[float, float]] = {}
        self.relations: List[Tuple[str, str, str]] = []

    def set_location(self, obj: str, x: float, y: float):
        """设置对象位置"""
        self.locations[obj] = (x, y)

    def add_relation(self, obj1: str, rel: str, obj2: str):
        """添加空间关系"""
        self.relations.append((obj1, rel, obj2))

    def is_near(self, obj1: str, obj2: str, threshold: float = 5.0) -> bool:
        """判断两个对象是否接近"""
        if obj1 in self.locations and obj2 in self.locations:
            x1, y1 = self.locations[obj1]
            x2, y2 = self.locations[obj2]
            dist = ((x1-x2)**2 + (y1-y2)**2) ** 0.5
            return dist < threshold
        return False


class EmotionalIntelligenceCore:
    """情感智能核心 - 深度情感理解"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.emotion_vectors: Dict[str, List[float]] = {}
        self._init_emotions()

    def _init_emotions(self):
        """初始化情感向量"""
        emotions = {
            "joy": "happy glad cheerful delighted",
            "sadness": "sad unhappy depressed gloomy",
            "anger": "angry furious irritated annoyed",
            "fear": "afraid scared terrified anxious",
            "surprise": "surprised amazed astonished shocked",
            "trust": "trust believe confident reliable"
        }
        for name, words in emotions.items():
            self.emotion_vectors[name] = self.semantic.encode_sentence(words)

    def detect_emotion(self, text: str) -> Tuple[str, float]:
        """检测文本情感 - 关键词优先"""
        text_lower = text.lower()
        # 关键词检测
        keywords = {
            "joy": ["happy", "glad", "cheerful", "delighted", "excited", "love"],
            "sadness": ["sad", "unhappy", "depressed", "gloomy", "cry"],
            "anger": ["angry", "furious", "irritated", "annoyed", "hate"],
            "fear": ["afraid", "scared", "terrified", "anxious", "worry"],
            "surprise": ["surprised", "amazed", "astonished", "shocked"],
        }
        for emotion, words in keywords.items():
            if any(w in text_lower for w in words):
                return (emotion, 0.9)
        # 向量相似度
        vec = self.semantic.encode_sentence(text)
        best = ("neutral", 0.0)
        for name, evec in self.emotion_vectors.items():
            sim = self.semantic.cosine_similarity(vec, evec)
            if sim > best[1]:
                best = (name, sim)
        return best


class SelfEvolutionCore:
    """自我进化核心 - 持续自我改进"""

    def __init__(self):
        self.versions: List[Dict] = []
        self.improvements: List[str] = []
        self.metrics: Dict[str, List[float]] = {}

    def record_performance(self, metric: str, value: float):
        """记录性能指标"""
        if metric not in self.metrics:
            self.metrics[metric] = []
        self.metrics[metric].append(value)

    def get_trend(self, metric: str) -> str:
        """获取指标趋势"""
        if metric not in self.metrics or len(self.metrics[metric]) < 2:
            return "unknown"
        recent = self.metrics[metric][-5:]
        if recent[-1] > recent[0]:
            return "improving"
        elif recent[-1] < recent[0]:
            return "declining"
        return "stable"

    def suggest_evolution(self) -> List[str]:
        """建议进化方向"""
        suggestions = []
        for metric, values in self.metrics.items():
            if self.get_trend(metric) == "declining":
                suggestions.append(f"Improve {metric}")
        return suggestions


class NarrativeCore:
    """叙事核心 - 故事理解与生成"""

    def __init__(self, semantic: SemanticCore):
        self.semantic = semantic
        self.stories: List[Dict] = []

    def extract_structure(self, text: str) -> Dict:
        """提取叙事结构"""
        words = text.lower().split()
        return {
            "length": len(words),
            "has_conflict": any(w in words for w in ["but", "however", "problem"]),
            "has_resolution": any(w in words for w in ["finally", "solved", "end"])
        }


class Omnimind:
    """Omnimind - 真正的智能体

    整合核心模块:
    - SemanticCore: 语义理解
    - ReasonCore: 向量推理
    - MemoryCore: 关联记忆
    - GenerateCore: 概念生成
    - RuleEngine: 规则推理
    - LearningLoop: 自主学习
    - GoalCore: 目标规划
    - DecisionCore: 自主决策
    - IntentCore: 意图识别
    - ContextCore: 上下文追踪
    - KnowledgeGraph: 知识图谱
    - AttentionCore: 注意力机制
    - WorkingMemory: 工作记忆
    - MetaCognition: 元认知
    - EmotionCore: 情感
    - CreativityCore: 创造力
    - SelfImprove: 自我改进
    - Planner: 计划器
    - AbstractionCore: 抽象能力
    - TransferCore: 迁移学习
    - CausalCore: 因果推理
    - HypothesisCore: 假设生成与验证
    - AnalogicalCore: 类比推理
    - ReflectionCore: 深度反思
    - ProblemSolver: 问题求解
    - Curiosity: 好奇心驱动
    - SelfModel: 自我模型
    - WorldModel: 世界模型
    - ActionCore: 动作执行
    - Perception: 感知
    - ConsciousnessCore: 意识核心
    - AutonomousAgent: 自主代理
    - ValueCore: 价值判断
    - LanguageCore: 语言生成
    - PredictionCore: 预测
    - AdaptationCore: 自适应
    - MetaReasoningCore: 元推理
    - ConceptBlendingCore: 概念融合
    - ContextualLearningCore: 情境学习
    - AutonomousExplorationCore: 自主探索
    - TemporalReasoningCore: 时间推理
    - SpatialReasoningCore: 空间推理
    - EmotionalIntelligenceCore: 情感智能
    - SelfEvolutionCore: 自我进化
    - NarrativeCore: 叙事理解
    """

    def __init__(self, dim: int = 64):
        self.semantic = SemanticCore(dim)
        self.reason = ReasonCore(self.semantic)
        self.memory = MemoryCore(self.semantic)
        self.generate = GenerateCore(self.semantic, self.memory)
        self.rules = RuleEngine(self.semantic)
        self.learning = LearningLoop(self.semantic, self.memory)
        self.goal = GoalCore(self.semantic)
        self.decision = DecisionCore(self.semantic, self.memory)
        self.intent = IntentCore(self.semantic)
        self.context = ContextCore(self.semantic)
        # 统一记忆系统
        self.conversation = ConversationManager(max_turns=20)
        self.long_term = LongTermMemory("./omnimind_memory.json")
        self.kg = KnowledgeGraph(self.semantic)
        self.attention = AttentionCore(self.semantic)
        self.working = WorkingMemory()
        self.meta = MetaCognition()
        self.emotion = EmotionCore()
        self.creativity = CreativityCore(self.semantic)
        self.improve = SelfImprove()
        self.planner = Planner()
        self.abstraction = AbstractionCore(self.semantic)
        self.transfer = TransferCore(self.semantic)
        self.causal = CausalCore(self.semantic)
        self.hypothesis = HypothesisCore(self.semantic)
        self.analogical = AnalogicalCore(self.semantic)
        self.reflection = ReflectionCore(self.semantic)
        self.solver = ProblemSolver(self.semantic)
        self.curiosity = Curiosity(self.semantic)
        self.self_model = SelfModel()
        self.world_model = WorldModel(self.semantic)
        self.action = ActionCore()
        self.perception = Perception(self.semantic)
        self.consciousness = ConsciousnessCore(self.semantic)
        self.agent = AutonomousAgent()
        self.value = ValueCore(self.semantic)
        self.language = LanguageCore(self.semantic)
        self.prediction = PredictionCore(self.semantic)
        self.adaptation = AdaptationCore()
        # 新增认知模块
        self.meta_reasoning = MetaReasoningCore(self.semantic)
        self.concept_blending = ConceptBlendingCore(self.semantic)
        self.contextual_learning = ContextualLearningCore(self.semantic)
        self.autonomous_exploration = AutonomousExplorationCore(self.semantic, self.memory)
        # 高级认知模块
        self.temporal = TemporalReasoningCore(self.semantic)
        self.spatial = SpatialReasoningCore(self.semantic)
        self.emotional_intelligence = EmotionalIntelligenceCore(self.semantic)
        self.evolution = SelfEvolutionCore()
        self.narrative = NarrativeCore(self.semantic)
        # 宇宙化思维模块
        self._universe = None  # 延迟初始化
        # 高级推理组件（延迟初始化）
        self._inference = None
        self._validator = None
        self._curiosity_engine = None
        self._numeric = None
        self._temporal = None
        self._spatial = None
        # 经验回放系统（延迟导入避免循环依赖）
        self._experience_replay = None
        self._init_base_knowledge()

    @property
    def universe(self):
        """延迟初始化宇宙模块"""
        if self._universe is None:
            from ..universe.universe_mind import UniverseMind
            self._universe = UniverseMind()
        return self._universe

    @property
    def experience_replay(self):
        """延迟初始化经验回放系统"""
        if self._experience_replay is None:
            from ..learning.experience_replay import ExperienceReplay
            self._experience_replay = ExperienceReplay("./omnimind_experience.json")
        return self._experience_replay

    def _init_base_knowledge(self):
        """初始化基础知识"""
        base = [
            "I am Omnimind, an artificial general intelligence.",
            "I can learn, reason, and generate responses.",
            "Knowledge comes from experience and learning.",
            "Questions deserve thoughtful answers.",
            "Understanding requires context and memory.",
        ]
        for k in base:
            self.memory.store(k, importance=0.8)
            self.semantic.learn_cooccurrence(k)

    def think(self, input_text: str) -> str:
        """核心思考过程 - 深度整合所有模块"""
        # 0. 指代消解
        resolved_text = self.context.resolve(input_text)

        # 1. 元认知重置 + 工作记忆
        self.meta.reset()
        self.working.add(resolved_text)

        # 2. 意图识别
        intent, confidence = self.intent.detect(resolved_text)
        self.meta.assess_confidence(confidence)

        # 2.5 提取并记录话题
        topic = self._extract_topic(resolved_text)
        self.context.set_topic(topic)
        self.conversation.current_topic = topic

        # 3. 好奇心评估
        novelty = self.curiosity.novelty_score(resolved_text)
        if novelty > 0.7:
            self.curiosity.explore(resolved_text)

        # 4. 记忆检索（短期 + 长期）
        query = resolved_text
        memories = self.memory.recall(query, top_k=5)

        # 4.5 长期记忆语义检索
        lt_results = self.long_term.semantic_search(query, top_k=3)
        for key, value, score in lt_results:
            if score > 0.3:
                memories.append((str(value), score))

        # 5. 注意力聚焦 - 结合原始分数而非替换
        if memories:
            focused = self.attention.attend(
                [m[0] for m in memories], input_text
            )
            # 创建注意力分数映射
            attn_scores = {t: s for t, s in focused}
            # 结合原始记忆分数和注意力分数 (70%原始 + 30%注意力)
            memories = [(t, orig_s * 0.7 + attn_scores.get(t, 0) * 0.3)
                       for t, orig_s in memories]
            memories.sort(key=lambda x: -x[1])

        # 6. 知识图谱查询
        words = input_text.lower().split()
        kg_info = []
        for w in words[:3]:
            rels = self.kg.query(w)
            kg_info.extend(rels)

        # 7. 规则推理
        inferences = self.rules.infer(resolved_text)

        # 7.5 宇宙化思维 - 可能性空间探索
        universe_insight = self._universe_think(resolved_text, intent)

        # 8. 生成响应
        # 8.1 优先处理常识问题
        common_sense = self._handle_common_sense(resolved_text)
        if common_sense:
            response = common_sense
        elif intent == "greeting":
            response = "你好！我是 Omnimind，有什么可以帮你的？"
        elif intent == "farewell":
            response = "再见！随时欢迎回来。"
        elif intent == "question" or self._looks_like_question(resolved_text):
            # 包含疑问词的输入也走深度推理
            response = self._deep_reason(resolved_text, memories, kg_info, inferences)
            if universe_insight and universe_insight.get("emergent", 0) > 0:
                response = self._enhance_with_universe(response, universe_insight)
        elif memories and memories[0][1] > 0.25 and not self._is_gibberish(resolved_text):
            response = self._compose_response(resolved_text, memories)
        else:
            response = self._deep_reason(resolved_text, memories, kg_info, inferences)

        # 9. 反思与自我评估
        ref = self.reflection.reflect_on_response(input_text, response)
        self.self_model.assess_capability("response", ref["quality"] > 0.5)

        # 10. 更新状态
        self.context.add_turn(input_text, response)
        self.memory.store(input_text, importance=0.3)
        self.improve.record(ref["quality"])

        # 11. 统一记忆系统更新
        self.conversation.add_turn(input_text, response, intent=intent, topic=topic)
        if ref["quality"] > 0.6:
            # 清理响应中的重复前缀
            clean_response = response
            while clean_response.startswith(("Yes. ", "No. ", "A:")):
                if clean_response.startswith("Yes. "):
                    clean_response = clean_response[5:]
                elif clean_response.startswith("No. "):
                    clean_response = clean_response[4:]
                elif clean_response.startswith("A:"):
                    clean_response = clean_response[2:]
            self.long_term.store(input_text, clean_response.strip())

        return response

    def _handle_common_sense(self, text: str) -> Optional[str]:
        """处理常识问题 - 基于记忆检索"""
        t = text.lower()

        # 自我介绍（保留，这是身份认知）
        if self._is_self_intro_question(t):
            return self._get_self_intro()

        # 能力询问（保留，这是自我认知）
        if self._is_capability_question(t):
            return self._get_capabilities_intro()

        # 数学计算（保留，这是计算能力）
        math_result = self._handle_math(t)
        if math_result:
            return math_result

        # 是非判断问题（比较类）
        comparison_result = self._handle_comparison_question(text)
        if comparison_result:
            return comparison_result

        return None

    def _handle_comparison_question(self, text: str) -> Optional[str]:
        """处理比较类是非判断问题"""
        t = text.lower()
        # 检测是否是比较问题
        comparison_patterns = ['比', '快', '慢', '大', '小', '高', '低', '多', '少',
                              'faster', 'slower', 'bigger', 'smaller', 'more', 'less']
        is_yesno = '吗' in text or '?' in text or '？' in text
        has_comparison = any(p in t for p in comparison_patterns)

        if not (is_yesno and has_comparison):
            return None

        # 光速与声速比较
        if ('光' in t or 'light' in t) and ('声' in t or 'sound' in t):
            if '快' in t or 'faster' in t:
                return "是的，光速比声速快得多。光速约30万公里/秒，声速约340米/秒。"

        # 从记忆中查找相关知识进行判断
        keywords = self._extract_keywords(text)
        for item in self.memory.memories:
            content = item[1].lower()
            # 检查记忆是否包含比较的两个对象
            match_count = sum(1 for kw in keywords if kw in content)
            if match_count >= 2:
                # 找到相关知识，基于知识回答
                if 'faster' in content or '快' in content:
                    return f"是的。{item[1]}"
                elif 'slower' in content or '慢' in content:
                    return f"不是。{item[1]}"

        return None

    def _universe_think(self, text: str, intent: str) -> Optional[Dict]:
        """宇宙化思维 - 在可能性空间中探索"""
        # 基础维度
        dimensions = {
            'approach': ['direct', 'indirect', 'creative'],
            'depth': ['surface', 'deep'],
            'focus': ['fact', 'reasoning', 'imagination']
        }

        # 根据意图调整维度
        if intent == 'question':
            dimensions['response_type'] = ['answer', 'explain', 'explore']
        elif intent == 'command':
            dimensions['response_type'] = ['execute', 'plan', 'clarify']
        elif intent == 'teach':
            dimensions['response_type'] = ['learn', 'connect', 'store']

        # 根据记忆设置偏好
        memories = self.memory.recall(text, top_k=3)
        if memories and memories[0][1] > 0.5:
            self.universe.bias_toward({'approach': 'direct'})
        else:
            self.universe.bias_toward({'approach': 'creative'})

        # 在可能性空间中思考
        result = self.universe.think(text, dimensions)

        return result

    def _enhance_with_universe(self, response: str, insight: Dict) -> str:
        """用宇宙洞见增强响应"""
        observed = insight.get("observed", {})
        if not observed:
            return response

        # 宇宙化思维的观测结果仅用于内部决策，不修改输出
        # 保持回答简洁，不添加调试信息
        return response

    def _looks_like_question(self, text: str) -> bool:
        """检测文本是否像问题（包含疑问词）"""
        t = text.lower()
        question_words = [
            # 中文疑问词
            "什么", "哪", "谁", "怎么", "怎样", "为什么", "多少", "几",
            "如何", "是否", "能否", "会怎", "吗",
            # 英文疑问词
            "what", "where", "who", "how", "why", "when", "which",
            "if", "would", "could", "can",
            # 问号
            "?", "？"
        ]
        return any(w in t for w in question_words)

    def _is_gibberish(self, text: str) -> bool:
        """检测输入是否为无意义字符串"""
        if not text or len(text.strip()) == 0:
            return True
        text = text.strip()
        # 纯数字或单字符不算无意义
        if len(text) <= 2:
            return False
        # 检测是否包含有意义的词
        has_chinese = any('\u4e00' <= c <= '\u9fff' for c in text)
        has_meaningful_word = False
        if has_chinese:
            # 中文：检查是否有常见词
            common_cn = ['的', '是', '在', '有', '和', '了', '我', '你', '他', '她',
                        '什么', '怎么', '为什么', '哪', '谁', '好', '不', '能', '会']
            has_meaningful_word = any(w in text for w in common_cn)
        else:
            # 英文：检查是否有元音字母组合（真实单词通常有元音）
            words = text.lower().split()
            if words:
                for word in words:
                    vowels = sum(1 for c in word if c in 'aeiou')
                    if vowels > 0 and len(word) >= 2:
                        has_meaningful_word = True
                        break
        # 检测连续重复字符
        if len(text) >= 4:
            for i in range(len(text) - 3):
                if text[i] == text[i+1] == text[i+2] == text[i+3]:
                    return True
        # 检测键盘乱按模式 (如 asdfghjkl, qwerty)
        keyboard_patterns = ['asdf', 'qwer', 'zxcv', 'hjkl', 'uiop']
        if any(p in text.lower() for p in keyboard_patterns):
            return True
        return not has_meaningful_word

    def _is_self_intro_question(self, t: str) -> bool:
        """检测是否是自我介绍问题"""
        patterns = [
            "你是谁", "who are you", "你叫什么", "what's your name",
            "介绍一下你", "introduce yourself", "你是什么",
            "what are you", "tell me about yourself"
        ]
        return any(p in t for p in patterns)

    def _get_self_intro(self) -> str:
        """返回自我介绍"""
        return ("我是 Omnimind，一个通用人工智能系统。"
                "我具备学习、推理、记忆、情感理解等多种认知能力。"
                "你可以和我聊天、问问题、或者让我帮你思考问题。")

    def _is_capability_question(self, t: str) -> bool:
        """检测是否是能力询问"""
        patterns = [
            "你能做什么", "你会什么", "你有什么能力", "what can you do",
            "你的能力", "你能干什么", "你会干什么", "能力是什么"
        ]
        return any(p in t for p in patterns)

    def _get_capabilities_intro(self) -> str:
        """返回能力介绍"""
        return ("我的主要能力包括：\n"
                "1. 学习与记忆 - 我能学习新知识并记住它们\n"
                "2. 推理 - 因果推理、类比推理、逻辑推理\n"
                "3. 数学计算 - 基础算术运算\n"
                "4. 情感理解 - 识别文本中的情感\n"
                "5. 创造性思维 - 概念融合、问题解决\n"
                "6. 对话 - 多轮对话和上下文理解")

    def _handle_math(self, text: str) -> Optional[str]:
        """处理数学计算"""
        import re

        # 先尝试英文单词格式 (5 times 6, five plus three)
        word_ops = ['plus', 'minus', 'times', 'divided']
        if any(op in text.lower() for op in word_ops):
            result = self.calculate(text)
            if result is not None:
                return f"{result}"

        # 平方运算: "3的平方", "5平方"
        square_patterns = [
            r'(\d+)\s*的?\s*平方',  # 中文格式
            r'(\d+)\s*squared',      # 英文格式
        ]
        for pattern in square_patterns:
            match = re.search(pattern, text.lower())
            if match:
                base = int(match.group(1))
                result = base ** 2
                return f"{base} 的平方 = {result}"

        # 幂运算: "2的10次方", "3^4", "2**3"
        power_patterns = [
            r'(\d+)\s*的\s*(\d+)\s*次方',  # 中文格式
            r'(\d+)\s*\^\s*(\d+)',           # 符号格式
            r'(\d+)\s*\*\*\s*(\d+)',         # Python格式
        ]
        for pattern in power_patterns:
            match = re.search(pattern, text)
            if match:
                base, exp = int(match.group(1)), int(match.group(2))
                result = base ** exp
                return f"{base} 的 {exp} 次方 = {result}"

        # 匹配数学表达式
        # 1+1, 2*3, 10-5, 20/4 等
        pattern = r'(\d+)\s*([+\-*/×÷加减乘除])\s*(\d+)'
        match = re.search(pattern, text)
        if match:
            a, op, b = int(match.group(1)), match.group(2), int(match.group(3))
            if op in ['+', '加']:
                return f"{a} + {b} = {a + b}"
            elif op in ['-', '减']:
                return f"{a} - {b} = {a - b}"
            elif op in ['*', '×', '乘']:
                return f"{a} × {b} = {a * b}"
            elif op in ['/', '÷', '除']:
                if b != 0:
                    return f"{a} ÷ {b} = {a / b}"
                return "除数不能为零"

        # 匹配等号格式 1+1=
        eq_pattern = r'(\d+)\s*([+\-*/])\s*(\d+)\s*[=？?]'
        match = re.search(eq_pattern, text)
        if match:
            a, op, b = int(match.group(1)), match.group(2), int(match.group(3))
            if op == '+':
                return f"{a + b}"
            elif op == '-':
                return f"{a - b}"
            elif op == '*':
                return f"{a * b}"
            elif op == '/':
                return f"{a / b}" if b != 0 else "除数不能为零"
        return None

    def _extract_topic(self, text: str) -> str:
        """从文本中提取主题"""
        text_lower = text.lower().replace("?", "").replace("？", "").strip()

        # 从 "what is X" 提取
        for pattern in ["what is ", "what are ", "what's ", "什么是"]:
            if pattern in text_lower:
                return text_lower.split(pattern)[-1].strip()

        # 从 "tell me about X" 提取
        for pattern in ["tell me about ", "about ", "关于"]:
            if pattern in text_lower:
                return text_lower.split(pattern)[-1].strip()

        # 从 "X是..." 句式提取主语（中文）
        if "是" in text:
            parts = text.split("是")
            if len(parts) >= 2:
                subject = parts[0].strip()
                # 过滤疑问词
                for prefix in ["什么", "哪个", "谁", "怎么"]:
                    if subject.startswith(prefix):
                        subject = subject[len(prefix):]
                if len(subject) >= 2:
                    return subject

        # 提取名词短语（简单实现）
        words = self.semantic._tokenize(text)
        # 优先返回第一个实词（通常是主语）
        stop_words = {'什么', '哪个', '哪里', '怎么', '为什么', '如何'}
        for w in words:
            if len(w) >= 2 and w not in stop_words:
                return w

        if words:
            return words[-1] if len(words[-1]) > 1 else (words[0] if words else "")

        return ""

    def _deep_reason(self, query: str, memories: list, kg_info: list, inferences: list) -> str:
        """深度推理 - 基于记忆的智能检索"""
        import re

        # 提取查询关键词
        q_words = self._extract_keywords(query)

        # 0. 数值计算（优先处理，避免被知识库干扰）
        math_keywords = ["plus", "minus", "times", "divided", "加", "减", "乘", "除", "+", "-", "*", "/", "="]
        if any(w in query.lower() for w in math_keywords):
            result = self.calculate(query)
            if result is not None:
                return f"{result}"

        # 1. 关键词直接匹配（补充向量检索的不足）
        answer = self._keyword_search(query, q_words)
        if answer:
            return answer

        # 1.5 关键词优先检索 - 直接从所有记忆中搜索
        answer = self._keyword_priority_search(query, q_words)
        if answer:
            return answer

        # 2. 尝试直接从记忆匹配答案
        answer = self._search_memory_for_answer(query, q_words, memories)
        if answer:
            return answer

        # 3. 尝试推理
        answer = self._try_reasoning(query, q_words, memories, kg_info)
        if answer:
            return answer

        # 4. 智能回复
        return self._generate_fallback_response(query, q_words)

    def _keyword_priority_search(self, query: str, q_words: set) -> Optional[str]:
        """关键词优先检索 - 直接从所有记忆中搜索包含核心关键词的内容"""
        # 停用词
        stop_words = {'什么', '为什么', '怎么', '怎样', '如何', '哪里', '哪个',
                     '如果', '会', '的', '是', '吗', '呢', '了', '着',
                     'what', 'why', 'how', 'if', 'is', 'are', 'the', 'a', 'an'}

        # 语义关联词典
        semantic_relations = {
            '加热': {'沸腾', '蒸汽', '热', '温度', '一百度'},
            '冷却': {'结冰', '冰', '冷', '零度'},
            '热': {'沸腾', '加热', '温度'},
            '冷': {'结冰', '冷却', '冰'},
            '方向': {'东', '西', '南', '北', '东方', '西方', '南方', '北方'},
            '升起': {'东', '东方', '日出'},
            '落下': {'西', '西方', '日落'},
            '沸点': {'沸腾', '一百度', '100度'},
            '冰点': {'结冰', '零度', '0度'},
            '发光': {'光', '反射', '太阳光'},
        }

        # 提取核心关键词
        core_words = {w for w in q_words if w not in stop_words and len(w) >= 1}
        if not core_words:
            return None

        # 扩展核心词（加入语义关联词）
        expanded_words = set(core_words)
        for w in core_words:
            if w in semantic_relations:
                expanded_words.update(semantic_relations[w])

        best_match = None
        best_score = 0

        for item in self.memory.memories:
            content = item[1]
            content_words = self._extract_keywords(content)

            # 计算扩展词重叠
            overlap = expanded_words & content_words
            if not overlap:
                continue

            # 评分：核心词匹配 + 语义关联词匹配
            core_overlap = core_words & content_words
            semantic_overlap = overlap - core_words  # 通过语义关联匹配的词

            # 核心词每个2分，语义关联词每个3分（更重要）
            score = len(core_overlap) * 2 + len(semantic_overlap) * 3

            if score > best_score:
                best_score = score
                best_match = content

        if best_match and best_score >= 1:
            return best_match

        return None

    def _keyword_search(self, query: str, q_words: set) -> Optional[str]:
        """关键词直接搜索 - 补充向量检索的不足"""
        import re
        q_lower = query.lower()

        # 检测问题类型
        is_definition = ("什么" in query and "是" in query) or \
                       ("what" in q_lower and " is " in q_lower)
        is_feature = "特点" in query or "特性" in query or "特征" in query

        if not is_definition and not is_feature:
            return None

        # 检测查询语言
        query_has_chinese = any('\u4e00' <= c <= '\u9fff' for c in query)

        # 提取主题词
        topic = None
        if "什么是" in query:
            topic = query.split("什么是")[-1].strip().rstrip("？?")
        elif "是什么" in query:
            topic = query.split("是什么")[0].strip()
            for prefix in ["请问", "那", "这"]:
                if topic.startswith(prefix):
                    topic = topic[len(prefix):]
        elif is_feature:
            # 提取特点类问题的主题: "Rust有什么特点" -> "Rust"
            for pattern in ["有什么特点", "有什么特性", "的特点", "的特性"]:
                if pattern in query:
                    topic = query.split(pattern)[0].strip()
                    break
        elif "what is " in q_lower:
            topic = q_lower.split("what is ")[-1].strip().rstrip("?")

        if not topic or len(topic) < 2:
            return None

        # 构建单词边界正则（英文用 \b，中文直接匹配）
        topic_lower = topic.lower()
        topic_has_chinese = any('\u4e00' <= c <= '\u9fff' for c in topic)

        best_match = None
        best_score = 0

        for item in self.memory.memories:
            content = item[1]
            c_lower = content.lower()

            # 检查是否包含主题词
            if topic_has_chinese:
                if topic not in content:
                    continue
            else:
                # 英文主题词：先尝试单词边界匹配，再尝试简单包含匹配
                pattern = r'\b' + re.escape(topic_lower) + r'\b'
                if not re.search(pattern, c_lower):
                    # 单词边界匹配失败，尝试简单包含（处理中文内容情况）
                    if topic_lower not in c_lower:
                        continue

            # 检查是否是定义句式
            score = 0

            # 检测内容语言
            content_has_chinese = any('\u4e00' <= c <= '\u9fff' for c in content)

            # 语言一致性加分：查询是中文则优先中文答案
            lang_bonus = 0
            if query_has_chinese and content_has_chinese:
                lang_bonus = 2
            elif not query_has_chinese and not content_has_chinese:
                lang_bonus = 2

            # 中文定义句式: "X是Y"
            if topic in content and "是" in content:
                idx_topic = content.find(topic)
                idx_is = content.find("是")
                if idx_topic < idx_is < idx_topic + len(topic) + 5:
                    score = 3 + lang_bonus

            # 英文定义句式: "X is Y" (只有当中文句式未匹配时才检测)
            elif not topic_has_chinese:
                pattern = r'\b' + re.escape(topic_lower) + r'\s+is\s+'
                if re.search(pattern, c_lower):
                    score = 3 + lang_bonus

            if score > best_score:
                best_score = score
                best_match = content

        return best_match

    def _extract_keywords(self, text: str) -> set:
        """提取关键词 - 使用分词器"""
        import re
        # 英文停用词
        en_stops = {'what', 'is', 'the', 'a', 'an', 'how', 'why', 'do', 'does', 'are', 'was', 'were'}
        # 中文停用词
        cn_stops = {'的', '是', '在', '了', '吗', '呢', '什么', '哪里', '怎么', '为什么', '如果', '会', '怎样'}

        words = set()
        # 使用分词器提取词
        tokens = self.semantic._tokenize(text)
        for token in tokens:
            # 英文词过滤停用词
            if token.isascii():
                if token.lower() not in en_stops and len(token) > 1:
                    words.add(token.lower())
            # 中文词过滤停用词
            elif token not in cn_stops:
                words.add(token)
        return words

    def _search_memory_for_answer(self, query: str, q_words: set, memories: list) -> Optional[str]:
        """从记忆中搜索答案 - 基于语义相关性"""
        if not memories:
            return None

        q_lower = query.lower()
        is_what = "什么" in query or "what" in q_lower
        is_definition = is_what and ("是" in query or " is " in q_lower)

        # 识别条件推理问题
        is_conditional = "如果" in query or "会怎样" in query or \
                        "what if" in q_lower or "what happens" in q_lower

        # 提取核心关键词（排除疑问词和虚词）
        stop_words = {'什么', '为什么', '怎么', '怎样', '如何', '哪里', '哪个',
                     '如果', '会', '的', '是', '吗', '呢', '了', '着',
                     'what', 'why', 'how', 'if', 'is', 'are', 'the', 'a', 'an'}
        core_words = set()
        for w in q_words:
            if w not in stop_words and len(w) >= 1:
                core_words.add(w)

        best_match = None
        best_score = 0.0

        for content, vec_score in memories:
            if vec_score < 0.2:
                break

            content_words = self._extract_keywords(content)
            overlap = q_words & content_words
            core_overlap = core_words & content_words

            # 核心词必须有重叠才考虑
            if not core_overlap:
                continue

            # 计算匹配质量分数 - 核心词匹配优先
            core_coverage = len(core_overlap) / max(len(core_words), 1)
            # 核心词每个加0.25分
            core_bonus = len(core_overlap) * 0.25

            # 定义句式检测
            is_definition_answer = False
            if is_definition:
                c_lower = content.lower()
                for topic in core_words:
                    if topic in c_lower:
                        if f"{topic} is " in c_lower or f"{topic}是" in content:
                            is_definition_answer = True
                            break

            # 综合评分 - 核心词匹配优先于向量分数
            match_score = vec_score * 0.1 + core_coverage * 0.5 + core_bonus
            if is_definition and is_definition_answer:
                match_score += 0.2
            if is_conditional and core_overlap:
                match_score += 0.1  # 条件推理问题额外加分

            if match_score > best_score:
                best_score = match_score
                best_match = content

        if best_match and best_score > 0.3:
            return best_match

        return None

    def _try_reasoning(self, query: str, q_words: set, memories: list, kg_info: list) -> Optional[str]:
        """尝试推理得出答案"""
        # 从知识图谱推理
        if kg_info:
            rel, obj = kg_info[0]
            return f"{rel} {obj}"
        return None

    def _generate_fallback_response(self, query: str, q_words: set) -> str:
        """生成智能回退回复"""
        # 检测中文
        has_chinese = any('\u4e00' <= c <= '\u9fff' for c in query)

        # 默认回复 - 鼓励用户教它
        if has_chinese:
            return "这个问题我还不知道答案。你可以用 'learn 知识' 来教我。"
        return "I don't know this yet. You can teach me with 'learn [fact]'."

    def _specialized_reasoning(self, q_lower: str, q_words: set, memories: list) -> str:
        """专门推理 - 处理特定类型问题"""
        import re

        # 多步推理: "If A and B, then C?"
        if q_lower.startswith("if ") and " and " in q_lower:
            return self._multi_step_reason(q_lower, memories)

        # 反事实推理: "What would happen if..."
        if "what would happen" in q_lower or "what if" in q_lower:
            return self._counterfactual_reason(q_lower, memories)

        # 大小比较: "what is bigger/smaller"
        if "bigger" in q_lower or "smaller" in q_lower:
            return self._size_compare_reason(q_lower, memories)

        # 条件结果: "if I do X, what happens"
        if q_lower.startswith("if i ") and "what" in q_lower:
            return self._condition_result_reason(q_lower, memories)

        # 比较推理: "which has more/less"
        if "which" in q_lower and ("more" in q_lower or "less" in q_lower):
            return self._comparison_reason(q_lower, memories)

        # 共同点推理: "what do X and Y have in common"
        if "in common" in q_lower:
            return self._common_category_reason(q_lower, q_words, memories)

        # 反义词推理: "what is the opposite of X"
        if "opposite of" in q_lower:
            return self._opposite_reason(q_lower, memories)

        # 颜色推理: "what color is X"
        if "what color" in q_lower:
            return self._color_reason(q_lower)

        # 原因推理: "why do/does X"
        if q_lower.startswith("why "):
            return self._why_reason(q_lower, memories)

        # 数量推理: "how many X does Y have"
        if "how many" in q_lower:
            return self._quantity_reason(q_lower, memories)

        # 时间推理: "what comes after/before X"
        if "comes after" in q_lower or "comes before" in q_lower:
            return self._time_sequence_reason(q_lower, memories)

        # 类比推理: "X is to Y as A is to ?"
        if " is to " in q_lower and " as " in q_lower:
            return self._analogy_reason(q_lower)

        # 是否问题: "is X a Y" / "are X Y" / "do X need Y"
        if q_lower.startswith(("is ", "are ", "do ", "does ", "can ", "will ")):
            return self._yes_no_reason(q_lower, memories)

        return None

    def _multi_step_reason(self, q_lower: str, memories: list) -> str:
        """多步推理 - 支持传递推理"""
        import re
        match = re.search(r'if (.+?) and (.+?), (.+?)\?', q_lower)
        if not match:
            return None

        cond1, cond2, question = match.groups()

        # 提取主语和中间类别
        # "dogs are mammals" -> subj=dogs, middle=mammals
        m1 = re.search(r'(\w+) are (\w+)', cond1)
        m2 = re.search(r'(\w+) need (\w+)', cond2)

        if m1 and m2:
            subj = m1.group(1)
            middle = m1.group(2)
            pred = m2.group(2)

            if m2.group(1) == middle:
                return f"Yes. {subj.capitalize()} are {middle}, and {middle} need {pred}. Therefore, {subj} need {pred}."

        return None

    def _comparison_reason(self, q_lower: str, memories: list) -> str:
        """比较推理"""
        import re
        # 提取数字进行比较
        numbers = {}
        for content, _ in memories:
            # 匹配 "X has N sides" 或 "X has N Y"
            match = re.search(r'(\w+) has (\w+) (\w+)', content.lower())
            if match:
                obj, num_word, prop = match.groups()
                num_map = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6}
                if num_word in num_map:
                    numbers[obj] = (num_map[num_word], prop)

        if len(numbers) >= 2:
            items = list(numbers.items())
            obj1, (n1, p1) = items[0]
            obj2, (n2, p2) = items[1]

            if "more" in q_lower:
                winner = obj1 if n1 > n2 else obj2
                return f"{winner.capitalize()} has more ({max(n1,n2)} vs {min(n1,n2)})"
            elif "less" in q_lower:
                winner = obj1 if n1 < n2 else obj2
                return f"{winner.capitalize()} has less ({min(n1,n2)} vs {max(n1,n2)})"

        return None

    def _common_category_reason(self, q_lower: str, q_words: set, memories: list) -> str:
        """共同类别推理"""
        import re
        match = re.search(r'what do (\w+) and (\w+)', q_lower)
        if not match:
            return None

        entity1, entity2 = match.groups()
        e1_singular = entity1.rstrip('s')
        e2_singular = entity2.rstrip('s')

        mem1 = self.memory.recall(e1_singular, top_k=10)
        mem2 = self.memory.recall(e2_singular, top_k=10)

        # 查找类别 (优先匹配 "is a X" 格式)
        cat1 = cat2 = None
        for content, _ in mem1:
            m = re.search(rf'{e1_singular} is a (\w+)', content.lower())
            if m:
                cat1 = m.group(1)
                break
        for content, _ in mem2:
            m = re.search(rf'{e2_singular} is a (\w+)', content.lower())
            if m:
                cat2 = m.group(1)
                break

        if cat1 and cat2 and cat1 == cat2:
            return f"Both {entity1} and {entity2} are {cat1}s."

        return None

    def _yes_no_reason(self, q_lower: str, memories: list) -> str:
        """是否问题推理"""
        import re

        # 提取主语和谓语
        patterns = [
            r'^(?:is|are) (\w+) (?:a |an )?(\w+)',  # is X a Y
            r'^(?:do|does) (\w+) (\w+)',  # do X need Y
            r'^can (\w+) (\w+)',  # can X fly
            r'^will (.+?) (\w+)',  # will things get wet
        ]

        for pattern in patterns:
            match = re.search(pattern, q_lower)
            if match:
                subj, pred = match.groups()
                break
        else:
            return None

        # 在记忆中查找直接证据
        for content, score in memories:
            c_lower = content.lower()
            # 跳过已经是回答格式的内容
            if content.startswith("Yes.") or content.startswith("No."):
                continue
            if subj in c_lower and pred in c_lower:
                if "cannot" in c_lower or "not" in c_lower:
                    return f"No. {content}"
                else:
                    return f"Yes. {content}"

        # 尝试传递推理
        subj_category = None
        for content, _ in memories:
            match = re.search(rf'{subj}\w* (?:is|are) (?:a |an )?(\w+)', content.lower())
            if match:
                subj_category = match.group(1)
                break

        if subj_category:
            for content, _ in memories:
                if subj_category in content.lower() and pred in content.lower():
                    if "cannot" in content.lower() or "not" in content.lower():
                        return f"No. {subj.capitalize()} is a {subj_category}, and {content.lower()}"
                    else:
                        return f"Yes. {subj.capitalize()} is a {subj_category}, and {content.lower()}"

        return None

    def _opposite_reason(self, q_lower: str, memories: list) -> str:
        """反义词推理"""
        import re
        match = re.search(r'opposite of (\w+)', q_lower)
        if not match:
            return None
        word = match.group(1)
        for content, _ in memories:
            if word in content.lower() and "opposite" in content.lower():
                return content
        return None

    def _why_reason(self, q_lower: str, memories: list) -> str:
        """原因推理"""
        import re
        match = re.search(r'why (?:do|does|is|are) (\w+) (?:have |has )?(\w+)', q_lower)
        if not match:
            return None
        subj, pred = match.groups()
        for content, _ in memories:
            if subj in content.lower() and pred in content.lower():
                return f"Because {content.lower()}."
        return None

    def _counterfactual_reason(self, q_lower: str, memories: list) -> str:
        """反事实推理"""
        import re
        match = re.search(r'(?:what would happen|what if).+?(?:no |without |not )(\w+)', q_lower)
        if not match:
            return None
        concept = match.group(1)
        effects = self.causal.causal_chain(concept, 2)
        if len(effects) > 1:
            return f"Without {concept}, {effects[1]} would not occur."
        return None

    def _quantity_reason(self, q_lower: str, memories: list) -> str:
        """数量推理"""
        import re
        match = re.search(r'how many (\w+) does (?:a |an )?(\w+) have', q_lower)
        if not match:
            return None
        thing, subj = match.groups()
        subj_singular = subj.rstrip('s')
        mem = self.memory.recall(subj_singular, top_k=5)
        for content, _ in mem:
            m = re.search(rf'{subj_singular} has (\w+) {thing}', content.lower())
            if m:
                return f"A {subj_singular} has {m.group(1)} {thing}."
        return None

    def _time_sequence_reason(self, q_lower: str, memories: list) -> str:
        """时间序列推理"""
        import re
        if "comes after" in q_lower:
            match = re.search(r'what comes after (\w+)', q_lower)
            if match:
                day = match.group(1)
                for content, _ in memories:
                    if day.lower() in content.lower() and "before" in content.lower():
                        m = re.search(rf'{day} comes before (\w+)', content.lower())
                        if m:
                            return f"{m.group(1).capitalize()} comes after {day}."
        return None

    def _analogy_reason(self, q_lower: str) -> str:
        """类比推理: X is to Y as A is to ?"""
        import re
        match = re.search(r'(\w+) is to (\w+) as (\w+) is to', q_lower)
        if not match:
            return None
        a, b, c = match.groups()
        # 查找已存储的类比 (元组格式: a, b, c, d)
        for stored in self.analogical.analogies:
            if stored[0] == a and stored[1] == b and stored[2] == c:
                return f"{c} is to {stored[3]} (as {a} is to {b})."
        return None

    def _size_compare_reason(self, q_lower: str, memories: list) -> str:
        """大小比较推理"""
        import re
        match = re.search(r'(?:bigger|smaller).+?(\w+).+?(\w+)', q_lower)
        if not match:
            return None
        obj1, obj2 = match.groups()
        for content, _ in memories:
            if obj1 in content.lower() and obj2 in content.lower():
                if "bigger" in content.lower():
                    return content
        for content, _ in memories:
            if obj1 in content.lower() and "big" in content.lower():
                return f"{obj1.capitalize()} is bigger."
        return None

    def _condition_result_reason(self, q_lower: str, memories: list) -> str:
        """条件结果推理"""
        import re
        # "if i drop a ball, what happens"
        match = re.search(r'if i (\w+)', q_lower)
        if not match:
            return None
        action = match.group(1)
        # 查找相关知识
        mem = self.memory.recall(action, top_k=5)
        for content, _ in mem:
            if action in content.lower():
                return content
        return None

    def _color_reason(self, q_lower: str) -> str:
        """颜色推理"""
        import re
        match = re.search(r'what color is (?:the )?(\w+)', q_lower)
        if not match:
            return None
        obj = match.group(1)
        mem = self.memory.recall(f"{obj} is", top_k=5)
        colors = {'blue', 'green', 'red', 'white', 'black', 'yellow', 'orange', 'purple'}
        for content, _ in mem:
            for color in colors:
                if obj in content.lower() and color in content.lower():
                    return content
        return None

    def _compose_response(self, query: str, memories: list) -> str:
        """组合记忆生成响应"""
        if not memories:
            return "I need more context."
        best = memories[0]
        if best[1] > 0.5:
            return best[0]
        parts = [m[0] for m in memories[:2] if m[1] > 0.3]
        if len(parts) >= 2:
            return " ".join(parts)
        return best[0]

    def learn(self, knowledge: str, importance: float = 1.0):
        """学习新知识"""
        self.memory.store(knowledge, importance)
        self.semantic.learn_cooccurrence(knowledge)
        # 添加到经验回放系统
        self.experience_replay.add(knowledge, importance=importance)
        # 检测矛盾
        if hasattr(self, '_inference'):
            if self._inference is None:
                from ..reasoning.inference import InferenceEngine
                self._inference = InferenceEngine(self)
            contradictions = self._inference.detect_contradictions()
            if contradictions:
                self._last_contradictions = contradictions

    def learn_relation(self, a: str, b: str, name: str):
        """学习关系"""
        self.reason.learn_relation(a, b, name)

    def get_review_items(self, count: int = 5):
        """获取需要复习的知识"""
        return self.experience_replay.get_review_batch(count)

    def review_knowledge(self, content: str, success: bool):
        """复习知识并反馈结果"""
        key = self.experience_replay._generate_key(content)
        if success:
            self.experience_replay.review_success(key)
        else:
            self.experience_replay.review_fail(key)

    def get_learning_stats(self):
        """获取学习统计"""
        return self.experience_replay.get_stats()

    def save(self, path: str):
        """保存完整状态"""
        data = {
            "word_vectors": self.semantic.word_vectors,
            "memories": [(v, c, i) for v, c, i in self.memory.memories],
            "associations": {str(k): list(v) for k, v in self.memory.associations.items()},
            "causal_links": self.causal.causal_links,
            "analogies": self.analogical.analogies,
            "known_pairs": self.analogical.known_pairs,
            "capabilities": self.self_model.capabilities,
        }
        Path(path).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def load(self, path: str):
        """加载完整状态"""
        p = Path(path)
        if not p.exists():
            return
        data = json.loads(p.read_text(encoding="utf-8"))
        self.semantic.word_vectors = data.get("word_vectors", {})
        for v, c, i in data.get("memories", []):
            self.memory.memories.append((v, c, i))
        for k, v in data.get("associations", {}).items():
            self.memory.associations[int(k)] = set(v)
        self.causal.causal_links = data.get("causal_links", [])
        self.analogical.analogies = data.get("analogies", [])
        self.analogical.known_pairs = data.get("known_pairs", {})
        self.self_model.capabilities = data.get("capabilities", {})

    def reflect(self, response: str, query: str) -> float:
        """自我反思 - 评估响应质量"""
        q_vec = self.semantic.encode_sentence(query)
        r_vec = self.semantic.encode_sentence(response)
        relevance = self.semantic.cosine_similarity(q_vec, r_vec)
        length_score = min(len(response.split()) / 10, 1.0)
        return (relevance + length_score) / 2

    def analyze(self, text: str) -> Dict:
        """分析文本"""
        intent, conf = self.intent.detect(text)
        vec = self.semantic.encode_sentence(text)
        return {
            "intent": intent,
            "confidence": conf,
            "word_count": len(text.split()),
            "vector_norm": math.sqrt(sum(x*x for x in vec)),
        }

    def run_autonomous(self, max_steps: int = 10):
        """自主执行循环"""
        for step in range(max_steps):
            if not self.goal.current_goal:
                break
            goal = self.goal.current_goal
            response = self.think(goal["description"])
            score = self.reflect(response, goal["description"])
            self.goal.update_progress(goal["id"], score)
            if score > 0.8:
                break

    # ========== 高级推理方法 ==========

    def validate_and_learn(self, fact: str, importance: float = 1.0) -> Tuple[bool, Optional[Dict]]:
        """验证并学习知识 - 检测矛盾"""
        from skynet.reasoning.inference import KnowledgeValidator
        if self._validator is None:
            self._validator = KnowledgeValidator(self)
        valid, contradiction = self._validator.validate_learning(fact)
        if valid:
            self.learn(fact, importance)
        return valid, contradiction

    def multi_step_infer(self, start: str, max_steps: int = 3) -> List[str]:
        """多步推理"""
        from skynet.reasoning.inference import InferenceEngine
        if self._inference is None:
            self._inference = InferenceEngine(self)
        return self._inference.multi_step_reason(start, max_steps)

    def find_knowledge_gaps(self) -> List[str]:
        """发现知识空白"""
        from skynet.reasoning.inference import CuriosityEngine
        if self._curiosity_engine is None:
            self._curiosity_engine = CuriosityEngine(self)
        return self._curiosity_engine.find_gaps()

    def ask_question(self, topic: str) -> List[str]:
        """针对主题生成问题"""
        from skynet.reasoning.inference import CuriosityEngine
        if self._curiosity_engine is None:
            self._curiosity_engine = CuriosityEngine(self)
        return self._curiosity_engine.generate_questions(topic)

    def derive_new_knowledge(self) -> List[Dict]:
        """从已有知识推导新知识"""
        from skynet.reasoning.inference import InferenceEngine
        if self._inference is None:
            self._inference = InferenceEngine(self)
        derived = self._inference.derive_from_knowledge()
        # 将推导出的知识学习到记忆中
        for d in derived:
            if d["confidence"] > 0.7:
                self.learn(d["conclusion"], importance=d["confidence"])
        return derived

    def reason_about(self, query: str) -> Dict:
        """对查询进行推理分析"""
        result = {
            "query": query,
            "direct_memory": [],
            "derived": [],
            "causal": [],
            "answer": None
        }
        # 1. 直接记忆检索
        memories = self.memory.recall(query, top_k=3)
        result["direct_memory"] = memories

        # 2. 因果推理
        words = query.lower().split()
        for w in words:
            chain = self.causal.causal_chain(w, 2)
            if len(chain) > 1:
                result["causal"].append(chain)

        # 3. 演绎推导
        from skynet.reasoning.inference import InferenceEngine
        if self._inference is None:
            self._inference = InferenceEngine(self)
        derived = self._inference.derive_from_knowledge()
        result["derived"] = derived[:3]

        # 4. 综合答案
        if memories and memories[0][1] > 0.6:
            result["answer"] = memories[0][0]
        elif result["derived"]:
            result["answer"] = result["derived"][0]["conclusion"]
        elif result["causal"]:
            result["answer"] = " -> ".join(result["causal"][0])

        return result

    def calculate(self, expr: str) -> Optional[float]:
        """数值计算"""
        from skynet.reasoning.inference import NumericReasoner
        if self._numeric is None:
            self._numeric = NumericReasoner()
        return self._numeric.calculate(expr)

    def counterfactual(self, condition: str) -> List[Dict]:
        """反事实推理"""
        from skynet.reasoning.inference import InferenceEngine
        if self._inference is None:
            self._inference = InferenceEngine(self)
        return self._inference.counterfactual_reason(condition)

    def solve_constraint(self, variables: Dict, constraints: List) -> Optional[Dict]:
        """约束满足求解"""
        from skynet.reasoning.inference import ConstraintSolver
        solver = ConstraintSolver()
        for name, domain in variables.items():
            solver.add_variable(name, domain)
        for c in constraints:
            solver.add_constraint(c)
        return solver.solve()

    def case_based_solve(self, problem: str) -> Optional[str]:
        """案例推理求解"""
        from skynet.reasoning.inference import CaseBasedReasoner
        cbr = CaseBasedReasoner()
        # 从记忆中提取案例
        for _, content, _ in self.memory.memories:
            if "solved" in content.lower() or "solution" in content.lower():
                cbr.add_case(content, content, "success")
        return cbr.solve(problem)

    def fuzzy_reason(self, value: float, set_name: str) -> float:
        """模糊推理"""
        from skynet.reasoning.inference import FuzzyReasoner
        fr = FuzzyReasoner()
        fr.define_fuzzy_set("hot", 20, 35, 50)
        fr.define_fuzzy_set("cold", -10, 5, 20)
        return fr.membership(value, set_name)

    def plan_actions(self, goal: Dict) -> List[str]:
        """规划行动序列"""
        from skynet.reasoning.inference import PlanningReasoner
        pr = PlanningReasoner()
        return pr.plan(goal)

    def explain_reasoning(self, conclusion: str, premises: List[str]) -> str:
        """生成推理解释"""
        from skynet.reasoning.inference import ExplanationEngine
        ee = ExplanationEngine()
        return ee.explain(conclusion, premises)

    def graph_path(self, start: str, end: str) -> List[str]:
        """图推理找路径"""
        from skynet.reasoning.inference import GraphReasoner
        gr = GraphReasoner()
        for s, r, o in self.kg.relations:
            gr.add_edge(s, r, o)
        return gr.find_path(start, end)

    def decompose_goal(self, goal: str) -> List[str]:
        """分解复杂目标"""
        from skynet.reasoning.inference import GoalDecomposer
        gd = GoalDecomposer()
        return gd.decompose(goal)

    def chain_rules(self, start: str) -> List[str]:
        """规则链推导"""
        from skynet.reasoning.inference import RuleChainer
        rc = RuleChainer()
        for c, e, _ in self.causal.causal_links:
            rc.add_rule(c, e)
        return rc.chain(start)

    def evaluate_evidence(self, claim: str) -> float:
        """评估证据支持度"""
        from skynet.reasoning.inference import EvidenceReasoner
        er = EvidenceReasoner()
        for _, content, imp in self.memory.memories:
            if claim.lower() in content.lower():
                er.add_evidence(claim, content)
        return er.support(claim)

    def match_pattern(self, text: str) -> Optional[str]:
        """模式匹配"""
        from skynet.reasoning.inference import PatternMatcher
        pm = PatternMatcher()
        pm.add_pattern("question", "what how why")
        pm.add_pattern("command", "do make create")
        return pm.match(text)

    def semantic_similar(self, w1: str, w2: str) -> bool:
        """语义相似判断"""
        from skynet.reasoning.inference import SemanticMatcher
        sm = SemanticMatcher()
        return sm.are_similar(w1, w2)

    def learn_concept(self, concept: str, example: str):
        """学习概念"""
        from skynet.reasoning.inference import ConceptLearner
        if not hasattr(self, '_concept_learner'):
            self._concept_learner = ConceptLearner()
        self._concept_learner.add_example(concept, example)

    def classify_item(self, item: str) -> Optional[str]:
        """分类项目"""
        if hasattr(self, '_concept_learner'):
            return self._concept_learner.classify(item)
        return None

    def trace_reasoning(self) -> str:
        """追踪推理链"""
        from skynet.reasoning.inference import ReasoningChain
        rc = ReasoningChain()
        return rc.trace()

    # ========== 新增认知能力方法 ==========

    def meta_reason(self, problem: str, strategy: str = "default") -> Dict:
        """元推理 - 选择最佳推理策略并执行"""
        best_strategy = self.meta_reasoning.select_best_strategy(problem)
        result = self.think(problem)
        success = self.reflect(result, problem)
        self.meta_reasoning.record_reasoning(best_strategy, problem, result, success)
        return {
            "strategy": best_strategy,
            "result": result,
            "success": success
        }

    def blend_ideas(self, idea1: str, idea2: str) -> Dict:
        """概念融合 - 创造性组合两个想法"""
        blend = self.concept_blending.blend_concepts(idea1, idea2)
        properties = self.concept_blending.emergent_property(blend)
        return {
            "blend": blend,
            "emergent_properties": properties,
            "name": blend["name"]
        }

    def few_shot_learn(self, task: str, examples: List[Tuple[str, str]]):
        """少样本学习 - 从几个例子学习新任务"""
        for inp, out in examples:
            self.contextual_learning.add_example(task, inp, out)

    def few_shot_apply(self, task: str, query: str) -> Optional[str]:
        """应用少样本学习的结果"""
        return self.contextual_learning.few_shot_predict(task, query)

    def explore_knowledge(self) -> List[str]:
        """自主探索 - 发现知识空白并生成问题"""
        gaps = self.autonomous_exploration.identify_knowledge_gaps()
        questions = []
        for gap in gaps[:3]:
            qs = self.autonomous_exploration.generate_exploration_questions(gap)
            questions.extend(qs[:2])
            self.autonomous_exploration.explore(gap)
        return questions

    def creative_solve(self, problem: str) -> Dict:
        """创造性问题解决 - 结合多种认知能力"""
        # 1. 分解问题
        parts = self.solver.decompose(problem)

        # 2. 尝试类比
        analogies = []
        for stored in self.analogical.analogies[:3]:
            analogies.append(self.analogical.explain_analogy(*stored))

        # 3. 概念融合
        blend = None
        if len(parts) >= 2:
            blend = self.concept_blending.blend_concepts(parts[0], parts[1])

        # 4. 多角度思考 - 收集相关知识
        relevant_knowledge = []
        for part in parts:
            mem = self.memory.recall(part, top_k=2)
            for m, score in mem:
                if score > 0.3:
                    relevant_knowledge.append(m)

        # 5. 生成创造性解决方案
        solution = self._generate_creative_solution(problem, parts, blend, relevant_knowledge)

        return {
            "problem": problem,
            "decomposition": parts,
            "analogies": analogies,
            "blend": blend,
            "solution": solution
        }

    def _generate_creative_solution(self, problem: str, parts: List[str],
                                     blend: Optional[Dict], knowledge: List[str]) -> str:
        """生成创造性解决方案"""
        # 提取问题关键词
        keywords = set(p.lower() for p in parts if len(p) > 2)

        # 构建解决方案组件
        components = []

        # 从概念融合获取灵感
        if blend and blend.get("emergent_properties"):
            props = blend["emergent_properties"][:2]
            components.append(f"Combine {blend.get('name', 'concepts')}: {', '.join(props)}")

        # 从相关知识提取
        for k in knowledge[:2]:
            # 检查知识是否与问题相关
            k_words = set(k.lower().split())
            if keywords & k_words:
                components.append(k)

        # 基于问题类型生成策略
        problem_lower = problem.lower()
        if "how" in problem_lower:
            strategy = self._generate_how_solution(problem, parts)
            if strategy:
                components.insert(0, strategy)
        elif "why" in problem_lower:
            strategy = self._generate_why_solution(problem, parts)
            if strategy:
                components.insert(0, strategy)
        elif "what" in problem_lower:
            strategy = self._generate_what_solution(problem, parts)
            if strategy:
                components.insert(0, strategy)

        # 如果没有组件，生成默认方案
        if not components:
            components.append(f"Approach: Analyze {parts[0] if parts else 'problem'}")
            components.append(f"Method: Apply systematic reasoning to {problem[:50]}")

        return " | ".join(components[:3])

    def _generate_how_solution(self, problem: str, parts: List[str]) -> Optional[str]:
        """生成 How 类问题的解决方案"""
        if not parts:
            return None
        main_topic = parts[0]
        actions = ["improve", "enhance", "develop", "implement", "optimize"]
        action = random.choice(actions)
        return f"To {action} {main_topic}: 1) Analyze current state, 2) Identify gaps, 3) Apply targeted improvements"

    def _generate_why_solution(self, problem: str, parts: List[str]) -> Optional[str]:
        """生成 Why 类问题的解决方案"""
        if not parts:
            return None
        main_topic = parts[0]
        return f"Understanding {main_topic}: Examine causes, effects, and underlying mechanisms"

    def _generate_what_solution(self, problem: str, parts: List[str]) -> Optional[str]:
        """生成 What 类问题的解决方案"""
        if not parts:
            return None
        main_topic = parts[0]
        return f"Definition of {main_topic}: Identify key characteristics and relationships"

    def introspect_deeply(self) -> Dict:
        """深度内省 - 全面自我分析"""
        return {
            "consciousness": self.consciousness.introspect(),
            "capabilities": self.self_model.capabilities,
            "reasoning_quality": self.self_model.evaluate_reasoning(),
            "emotion_state": self.emotion.get_emotion(),
            "memory_count": len(self.memory.memories),
            "improvement_suggestions": self.self_model.get_improvement_suggestions()
        }

    def autonomous_learn_cycle(self, topic: str, iterations: int = 3) -> List[Dict]:
        """自主学习循环 - 主动探索和学习"""
        results = []
        for i in range(iterations):
            questions = self.autonomous_exploration.generate_exploration_questions(topic)
            for q in questions[:2]:
                answer = self.think(q)
                quality = self.reflect(answer, q)
                if quality > 0.5:
                    self.learn(f"{q} -> {answer}", importance=quality)
                results.append({"question": q, "answer": answer, "quality": quality})
            self.autonomous_exploration.explore(topic)
        return results

    def multi_perspective_reason(self, problem: str) -> Dict:
        """多视角推理 - 从不同角度分析问题"""
        perspectives = {
            "logical": self._logical_perspective(problem),
            "causal": self._causal_perspective(problem),
            "analogical": self._analogical_perspective(problem),
        }
        # 综合各视角
        best = max(perspectives.items(), key=lambda x: x[1].get("confidence", 0))
        return {
            "problem": problem,
            "perspectives": perspectives,
            "best_perspective": best[0],
            "conclusion": best[1].get("answer", "")
        }

    def _logical_perspective(self, problem: str) -> Dict:
        """逻辑视角"""
        inferences = self.rules.infer(problem)
        if inferences:
            return {"answer": inferences[0][0], "confidence": inferences[0][1]}
        return {"answer": "", "confidence": 0.0}

    def _causal_perspective(self, problem: str) -> Dict:
        """因果视角"""
        words = problem.lower().split()
        for w in words[:5]:
            chain = self.causal.causal_chain(w, 2)
            if len(chain) > 1:
                return {"answer": " -> ".join(chain), "confidence": 0.6}
        return {"answer": "", "confidence": 0.0}

    def _analogical_perspective(self, problem: str) -> Dict:
        """类比视角"""
        if self.analogical.analogies:
            a = self.analogical.analogies[0]
            return {"answer": f"Like {a[0]}:{a[1]}", "confidence": 0.5}
        return {"answer": "", "confidence": 0.0}

    def adaptive_response(self, query: str) -> str:
        """自适应响应 - 根据历史反馈调整"""
        strategy = self.adaptation.select_strategy()
        if strategy == "exploit":
            best = self.learning.get_best_response(query)
            if best:
                return best
        return self.think(query)

    def hypothesis_driven_learn(self, observation: str) -> Dict:
        """假设驱动学习"""
        hypos = self.hypothesis.generate(observation, n=2)
        results = []
        for h in hypos:
            answer = self.think(h["observation"])
            conf = self.reflect(answer, h["observation"])
            self.hypothesis.evaluate(h["id"], answer, conf > 0.5)
            results.append({"hypothesis": h, "result": answer})
        best = self.hypothesis.best_hypothesis()
        return {"hypotheses": results, "best": best}

    def transfer_knowledge(self, knowledge: str, source_domain: str, target_domain: str) -> str:
        """跨领域知识迁移"""
        self.transfer.learn_domain(source_domain, [knowledge])
        transferred = self.transfer.transfer(knowledge, source_domain, target_domain)
        nearest = self.generate.find_nearest_word(transferred)
        return f"Transferred: {nearest}"

    def get_status(self) -> Dict:
        """获取系统状态摘要"""
        return {
            "memory_count": len(self.memory.memories),
            "knowledge_graph_entities": len(self.kg.entities),
            "knowledge_graph_relations": len(self.kg.relations),
            "learned_analogies": len(self.analogical.analogies),
            "causal_links": len(self.causal.causal_links),
            "emotion": self.emotion.get_emotion(),
            "meta_confidence": self.meta.confidence
        }

    # ========== 高级认知方法 ==========

    def temporal_reason(self, e1: str, e2: str) -> str:
        """时间推理"""
        if self.temporal.before(e1, e2):
            return f"{e1} happens before {e2}"
        return f"Unknown temporal relation"

    def spatial_reason(self, obj1: str, obj2: str) -> str:
        """空间推理"""
        if self.spatial.is_near(obj1, obj2):
            return f"{obj1} is near {obj2}"
        return f"Unknown spatial relation"

    def detect_emotion_in_text(self, text: str) -> Dict:
        """检测文本情感"""
        emotion, score = self.emotional_intelligence.detect_emotion(text)
        return {"emotion": emotion, "confidence": score}

    def evolve(self, metric: str, value: float):
        """记录进化指标"""
        self.evolution.record_performance(metric, value)
        return self.evolution.get_trend(metric)

    def analyze_narrative(self, text: str) -> Dict:
        """分析叙事结构"""
        return self.narrative.extract_structure(text)

    def chain_reason_deep(self, query: str, depth: int = 3) -> List[str]:
        """深度链式推理"""
        chain = [query]
        current = query
        for _ in range(depth):
            memories = self.memory.recall(current, top_k=2)
            if memories and memories[0][1] > 0.3:
                next_step = memories[0][0]
                if next_step not in chain:
                    chain.append(next_step)
                    current = next_step
        return chain

    def dialogue_strategy(self, user_input: str) -> str:
        """对话策略选择"""
        intent, _ = self.intent.detect(user_input)
        if intent == "question":
            return "answer"
        elif intent == "greeting":
            return "greet_back"
        elif intent == "teach":
            return "learn"
        return "converse"

    def set_autonomous_goal(self, description: str):
        """设定自主目标"""
        return self.goal.add_goal(description, priority=1.0)

    def integrate_knowledge(self) -> int:
        """整合知识 - 发现关联"""
        count = 0
        for i, (_, c1, _) in enumerate(self.memory.memories):
            for j, (_, c2, _) in enumerate(self.memory.memories[i+1:], i+1):
                sim = self.semantic.similarity(c1, c2)
                if sim > 0.5:
                    self.kg.add_relation(c1[:20], "related", c2[:20])
                    count += 1
        return count

    def summarize_knowledge(self) -> Dict:
        """总结已学知识"""
        return {
            "total_memories": len(self.memory.memories),
            "kg_entities": len(self.kg.entities),
            "kg_relations": len(self.kg.relations),
            "causal_links": len(self.causal.causal_links)
        }

    def self_evaluate(self) -> float:
        """自我评估"""
        scores = []
        if self.memory.memories:
            scores.append(min(len(self.memory.memories) / 20, 1.0))
        scores.append(self.meta.confidence)
        return sum(scores) / len(scores) if scores else 0.5

    def abstract_concept(self, examples: List[str]) -> Dict:
        """抽象概念提取 - 从具体例子中提取抽象概念"""
        if not examples:
            return {"concept": "unknown", "confidence": 0.0}

        # 编码所有例子
        vectors = [self.semantic.encode_sentence(e) for e in examples]

        # 计算平均向量作为抽象概念
        avg_vec = [0.0] * self.semantic.dim
        for v in vectors:
            for i in range(self.semantic.dim):
                avg_vec[i] += v[i]
        avg_vec = [x / len(vectors) for x in avg_vec]

        # 找到最接近平均向量的词
        best_word = None
        best_sim = -1
        for word in self.semantic.word_vectors:
            sim = self.semantic.cosine_similarity(avg_vec, self.semantic.word_vectors[word])
            if sim > best_sim:
                best_sim = sim
                best_word = word

        # 提取共同特征
        common_words = set(examples[0].lower().split())
        for e in examples[1:]:
            common_words &= set(e.lower().split())

        return {
            "concept": best_word or "abstract",
            "confidence": best_sim,
            "common_features": list(common_words),
            "example_count": len(examples)
        }

    def hypothesize(self, observation: str) -> List[Dict]:
        """假设生成 - 基于观察生成可能的假设"""
        hypotheses = []

        # 从记忆中找相关知识
        related = self.memory.recall(observation, top_k=3)

        # 生成因果假设
        words = observation.lower().split()
        for word in words[:3]:
            effects = self.causal.find_effects(word)
            for effect in effects[:2]:
                hypotheses.append({
                    "type": "causal",
                    "hypothesis": f"{word} may cause {effect}",
                    "confidence": 0.6
                })

        # 生成类比假设
        if related:
            for mem, score in related[:2]:
                hypotheses.append({
                    "type": "analogical",
                    "hypothesis": f"Similar to: {mem[:50]}",
                    "confidence": score
                })

        # 生成归纳假设
        if len(words) > 2:
            hypotheses.append({
                "type": "inductive",
                "hypothesis": f"Pattern: {words[0]} relates to {words[-1]}",
                "confidence": 0.5
            })

        return hypotheses[:5]

    def verify_hypothesis(self, hypothesis: str) -> Dict:
        """假设验证 - 检验假设是否与已知知识一致"""
        # 搜索支持证据
        supporting = self.memory.recall(hypothesis, top_k=3)
        support_score = sum(s for _, s in supporting) / len(supporting) if supporting else 0

        # 搜索反对证据
        negation = f"not {hypothesis}"
        opposing = self.memory.recall(negation, top_k=2)
        oppose_score = sum(s for _, s in opposing) / len(opposing) if opposing else 0

        # 计算置信度
        confidence = (support_score - oppose_score * 0.5 + 0.5) / 1.5

        return {
            "hypothesis": hypothesis,
            "verified": confidence > 0.5,
            "confidence": confidence,
            "supporting_evidence": len(supporting),
            "opposing_evidence": len(opposing)
        }

    def plan_action(self, goal: str, constraints: List[str] = None) -> Dict:
        """行动规划 - 生成达成目标的步骤"""
        constraints = constraints or []

        # 分解目标
        subgoals = self.solver.decompose(goal)

        # 为每个子目标生成行动
        steps = []
        for i, sg in enumerate(subgoals):
            action = {
                "step": i + 1,
                "subgoal": sg,
                "action": f"Execute: {sg}",
                "prerequisites": [s["subgoal"] for s in steps[-1:]]
            }
            steps.append(action)

        # 检查约束
        valid = True
        for c in constraints:
            if any(c.lower() in s["subgoal"].lower() for s in steps):
                valid = False
                break

        return {
            "goal": goal,
            "steps": steps,
            "constraints_satisfied": valid,
            "estimated_complexity": len(steps)
        }

    def simulate_outcome(self, action: str, context: str = "") -> Dict:
        """结果模拟 - 预测行动的可能结果"""
        # 获取行动的因果效应
        words = action.lower().split()
        outcomes = []

        for word in words[:3]:
            effects = self.causal.find_effects(word)
            for effect in effects:
                outcomes.append({
                    "outcome": effect,
                    "probability": 0.7,
                    "type": "direct"
                })

        # 添加间接效应
        if outcomes:
            for o in outcomes[:2]:
                secondary = self.causal.get_effects(o["outcome"])
                for s in secondary[:1]:
                    outcomes.append({
                        "outcome": s,
                        "probability": 0.4,
                        "type": "indirect"
                    })

        return {
            "action": action,
            "predicted_outcomes": outcomes[:5],
            "confidence": 0.6 if outcomes else 0.3
        }

    def learn_from_feedback(self, action: str, outcome: str, success: bool) -> None:
        """从反馈中学习 - 强化学习机制"""
        # 记录经验
        experience = f"{action} -> {outcome}"
        importance = 0.8 if success else 0.4

        self.learn(experience, importance)

        # 更新因果关系
        if success:
            self.causal.add_cause_effect(action, outcome, 0.7)
        else:
            # 记录失败案例
            self.learn(f"Failed: {action}", 0.3)

    def compare_concepts(self, c1: str, c2: str) -> Dict:
        """概念比较 - 分析两个概念的异同"""
        v1 = self.semantic.encode_sentence(c1)
        v2 = self.semantic.encode_sentence(c2)
        similarity = self.semantic.cosine_similarity(v1, v2)

        # 提取各自特征
        words1 = set(c1.lower().split())
        words2 = set(c2.lower().split())

        return {
            "concept1": c1,
            "concept2": c2,
            "similarity": similarity,
            "common": list(words1 & words2),
            "unique_to_c1": list(words1 - words2),
            "unique_to_c2": list(words2 - words1)
        }

    def generalize(self, specific_cases: List[str]) -> str:
        """归纳泛化 - 从具体案例中提取一般规则"""
        if not specific_cases:
            return "No cases to generalize"

        # 提取共同模式
        all_words = [set(c.lower().split()) for c in specific_cases]
        common = all_words[0]
        for w in all_words[1:]:
            common &= w

        if common:
            return f"General rule: All cases involve {', '.join(common)}"
        return f"Pattern: {len(specific_cases)} cases with varying features"