"""语义分析器 - 理解自然语言"""

from typing import List, Dict, Tuple, Optional
import re


class SemanticAnalyzer:
    """增强语义分析"""

    def __init__(self):
        self.entities = []
        self.relations = []
        self.context_history = []
        self.last_entities = []
        self._init_patterns()

    def _init_patterns(self):
        """初始化语义模式"""
        self.question_words = {
            "what": "definition",
            "who": "person",
            "where": "location",
            "when": "time",
            "why": "reason",
            "how": "method",
            "which": "choice",
            "can": "ability",
            "could": "possibility",
            "would": "conditional",
            "should": "advice"
        }
        self.stop_words = {
            "is", "are", "the", "a", "an", "to", "of", "in",
            "be", "was", "were", "been", "being", "have", "has",
            "had", "do", "does", "did", "will", "would", "could",
            "should", "may", "might", "must", "shall", "can",
            "for", "on", "with", "at", "by", "from", "as", "about",
            "how", "does", "relate"
        }
        self.pronouns = {
            "it": "thing", "this": "near", "that": "far",
            "they": "plural", "them": "plural_obj",
            "he": "male", "she": "female", "we": "group",
            "i": "self", "you": "listener"
        }
        # 情感词典
        self.positive_words = {
            "good", "great", "excellent", "amazing", "wonderful",
            "happy", "love", "like", "best", "perfect", "awesome",
            "nice", "beautiful", "fantastic", "brilliant", "thanks"
        }
        self.negative_words = {
            "bad", "terrible", "awful", "hate", "worst", "horrible",
            "sad", "angry", "wrong", "fail", "error", "problem",
            "bug", "issue", "broken", "stupid", "annoying"
        }
        # 意图模式
        self.intent_patterns = {
            "command": ["do", "make", "create", "run", "execute", "start", "stop"],
            "query": ["what", "how", "why", "when", "where", "who", "which"],
            "request": ["please", "can you", "could you", "would you", "help"],
            "statement": ["is", "are", "was", "were", "think", "believe"],
            "greeting": ["hello", "hi", "hey", "good morning", "good evening"],
            "farewell": ["bye", "goodbye", "see you", "later", "exit", "quit"]
        }

    def analyze_sentiment(self, text: str) -> Dict:
        """情感分析"""
        words = set(text.lower().split())
        pos = len(words & self.positive_words)
        neg = len(words & self.negative_words)
        if pos > neg:
            return {"sentiment": "positive", "score": pos - neg}
        elif neg > pos:
            return {"sentiment": "negative", "score": neg - pos}
        return {"sentiment": "neutral", "score": 0}

    def detect_intent(self, text: str) -> str:
        """意图识别"""
        text_lower = text.lower()
        for intent, patterns in self.intent_patterns.items():
            for p in patterns:
                if p in text_lower:
                    return intent
        return "unknown"

    def resolve_reference(self, text: str) -> str:
        """指代消解 - 解析代词引用"""
        words = text.lower().split()
        for word in words:
            if word in self.pronouns and self.last_entities:
                return text.replace(word, self.last_entities[0])
        return text

    def extract_entities(self, text: str) -> List[str]:
        """提取实体"""
        words = text.lower().split()
        self.entities = [
            w for w in words
            if len(w) > 2 and w not in self.stop_words
        ]
        return self.entities

    def detect_question_type(self, text: str) -> str:
        """检测问题类型"""
        text_lower = text.lower()
        for word, qtype in self.question_words.items():
            if text_lower.startswith(word) or f" {word} " in text_lower:
                return qtype
        return "general"

    def extract_subject(self, text: str) -> str:
        """提取主题 - 智能提取"""
        text_lower = text.lower()

        # 已知概念 - 直接匹配
        concepts = {
            "python": "python",
            "ai": "ai",
            "machine learning": "machine_learning",
            "deep learning": "deep_learning",
            "neural network": "neural_network",
            "javascript": "javascript",
            "java": "java",
            "llm": "llm",
            "gpt": "gpt",
            "transformer": "transformer",
            "cnn": "cnn",
            "data science": "data_science",
            "quantum computing": "quantum_computing"
        }

        # 先检查复合词
        for phrase, key in concepts.items():
            if phrase in text_lower:
                return key

        # 提取未知主题
        stop = {"what", "is", "are", "the", "a", "how", "why", "does"}
        words = [w for w in text_lower.split() if w not in stop and len(w) > 2]
        if words:
            return "_".join(words[:2])

        return None

    def analyze(self, text: str) -> Dict:
        """完整语义分析"""
        # 指代消解
        resolved_text = self.resolve_reference(text)

        entities = self.extract_entities(resolved_text)
        question_type = self.detect_question_type(resolved_text)
        subject = self.extract_subject(resolved_text)
        sentiment = self.analyze_sentiment(resolved_text)
        intent = self.detect_intent(resolved_text)

        # 保存实体用于后续指代消解
        if entities:
            self.last_entities = entities
            self.context_history.append(entities)

        return {
            "entities": entities,
            "count": len(entities),
            "question_type": question_type,
            "subject": subject,
            "is_question": "?" in text or question_type != "general",
            "sentiment": sentiment["sentiment"],
            "sentiment_score": sentiment["score"],
            "intent": intent,
            "resolved_text": resolved_text
        }

    def tag_pos(self, text: str) -> List[Tuple[str, str]]:
        """简单词性标注"""
        verbs = {"is", "are", "was", "were", "do", "does", "did",
                 "have", "has", "had", "make", "run", "create", "get"}
        nouns_suffix = ("tion", "ment", "ness", "ity", "er", "or")
        adj_suffix = ("ful", "less", "ous", "ive", "able", "ible")

        result = []
        for word in text.lower().split():
            if word in verbs:
                result.append((word, "VERB"))
            elif word in self.stop_words:
                result.append((word, "STOP"))
            elif word in self.pronouns:
                result.append((word, "PRON"))
            elif word.endswith(nouns_suffix):
                result.append((word, "NOUN"))
            elif word.endswith(adj_suffix):
                result.append((word, "ADJ"))
            elif word.isdigit():
                result.append((word, "NUM"))
            else:
                result.append((word, "NOUN"))
        return result

    def extract_keywords(self, text: str, top_n: int = 5) -> List[str]:
        """提取关键词"""
        words = text.lower().split()
        # 过滤停用词和短词
        candidates = [w for w in words if w not in self.stop_words and len(w) > 2]
        # 按词频排序
        freq = {}
        for w in candidates:
            freq[w] = freq.get(w, 0) + 1
        sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
        return [w for w, _ in sorted_words[:top_n]]

    def split_sentences(self, text: str) -> List[str]:
        """句子分割"""
        sentences = re.split(r'[.!?。！？]+', text)
        return [s.strip() for s in sentences if s.strip()]

    def similarity(self, text1: str, text2: str) -> float:
        """计算文本相似度 (Jaccard)"""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        if not words1 or not words2:
            return 0.0
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        return intersection / union if union > 0 else 0.0

    def extract_named_entities(self, text: str) -> Dict[str, List[str]]:
        """命名实体识别"""
        entities = {"PERSON": [], "ORG": [], "LOC": [], "NUM": [], "DATE": []}
        words = text.split()
        for word in words:
            if word[0].isupper() and len(word) > 1:
                entities["PERSON"].append(word)
            elif word.isdigit():
                entities["NUM"].append(word)
            elif re.match(r'\d{4}[-/]\d{1,2}[-/]\d{1,2}', word):
                entities["DATE"].append(word)
        return {k: v for k, v in entities.items() if v}

    def extract_semantic_roles(self, text: str) -> Dict:
        """语义角色标注"""
        words = text.lower().split()
        roles = {"agent": None, "action": None, "patient": None}
        verbs = {"is", "are", "do", "make", "create", "run", "get", "have"}
        for i, w in enumerate(words):
            if w in verbs:
                roles["action"] = w
                if i > 0:
                    roles["agent"] = words[i-1]
                if i < len(words) - 1:
                    roles["patient"] = words[i+1]
                break
        return {k: v for k, v in roles.items() if v}

    def update_context(self, text: str, response: str):
        """更新对话上下文"""
        self.context_history.append({
            "input": text,
            "output": response,
            "entities": self.last_entities
        })
        if len(self.context_history) > 10:
            self.context_history.pop(0)

    def get_context(self) -> List[Dict]:
        """获取对话上下文"""
        return self.context_history[-5:] if self.context_history else []

    def normalize(self, text: str) -> str:
        """文本规范化"""
        text = text.lower().strip()
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'[^\w\s?!.,]', '', text)
        return text
