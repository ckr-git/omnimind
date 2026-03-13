"""模式学习器 - 从数据中发现模式"""

from typing import Dict, List, Optional
from collections import Counter


class PatternLearner:
    """模式学习器"""

    def __init__(self):
        self.word_freq: Counter = Counter()
        self.bigrams: Counter = Counter()
        self.templates: Dict[str, str] = {}

    def learn_text(self, text: str):
        """从文本学习模式"""
        words = text.lower().split()
        self.word_freq.update(words)
        for i in range(len(words) - 1):
            self.bigrams[(words[i], words[i+1])] += 1

    def learn_template(self, name: str, template: str):
        """学习响应模板"""
        self.templates[name] = template

    def predict_next(self, word: str) -> Optional[str]:
        """预测下一个词"""
        candidates = [(w2, c) for (w1, w2), c in self.bigrams.items() if w1 == word]
        if candidates:
            return max(candidates, key=lambda x: x[1])[0]
        return None

    def get_common_words(self, n: int = 10) -> List[str]:
        """获取最常用词"""
        return [w for w, _ in self.word_freq.most_common(n)]
