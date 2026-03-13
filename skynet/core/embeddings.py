"""统一嵌入模块 - 支持多种嵌入后端"""

from typing import List, Optional, Protocol
from abc import ABC, abstractmethod
import math


class EmbeddingProvider(ABC):
    """嵌入提供者接口"""

    @property
    @abstractmethod
    def dim(self) -> int:
        """向量维度"""
        pass

    @abstractmethod
    def embed(self, text: str) -> List[float]:
        """单文本嵌入"""
        pass

    @abstractmethod
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """批量嵌入"""
        pass


class SentenceTransformerEmbedding(EmbeddingProvider):
    """基于 sentence-transformers 的真实语义嵌入"""

    def __init__(self, model_name: str = "paraphrase-multilingual-MiniLM-L12-v2"):
        """
        Args:
            model_name: 模型名称，推荐:
                - paraphrase-multilingual-MiniLM-L12-v2 (384维，多语言)
                - all-MiniLM-L6-v2 (384维，英文，快)
                - bge-small-zh-v1.5 (512维，中文优化)
        """
        self._model = None
        self._model_name = model_name
        self._dim = None

    def _load_model(self):
        """延迟加载模型"""
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer(self._model_name)
                self._dim = self._model.get_sentence_embedding_dimension()
            except ImportError:
                raise ImportError(
                    "请安装 sentence-transformers: pip install sentence-transformers"
                )

    @property
    def dim(self) -> int:
        if self._dim is None:
            self._load_model()
        return self._dim

    def embed(self, text: str) -> List[float]:
        self._load_model()
        embedding = self._model.encode(text, convert_to_numpy=True)
        return embedding.tolist()

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        self._load_model()
        embeddings = self._model.encode(texts, convert_to_numpy=True)
        return [e.tolist() for e in embeddings]


class OllamaEmbedding(EmbeddingProvider):
    """基于 Ollama 的嵌入"""

    def __init__(self, model: str = "nomic-embed-text", base_url: str = "http://localhost:11434"):
        self._model = model
        self._base_url = base_url
        self._dim = None

    @property
    def dim(self) -> int:
        if self._dim is None:
            # 通过一次嵌入获取维度
            test_emb = self.embed("test")
            self._dim = len(test_emb)
        return self._dim

    def embed(self, text: str) -> List[float]:
        import requests
        response = requests.post(
            f"{self._base_url}/api/embeddings",
            json={"model": self._model, "prompt": text}
        )
        response.raise_for_status()
        return response.json()["embedding"]

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return [self.embed(t) for t in texts]


class FallbackEmbedding(EmbeddingProvider):
    """回退嵌入 - 改进的本地实现"""

    def __init__(self, dim: int = 384):
        self._dim = dim
        self.idf: dict = {}
        self.doc_count = 0

    @property
    def dim(self) -> int:
        return self._dim

    def _tokenize(self, text: str) -> List[str]:
        """中英文分词"""
        text = text.lower()
        tokens = []
        current = []
        current_type = None

        for char in text:
            if '\u4e00' <= char <= '\u9fff':
                if current and current_type == 'en':
                    word = ''.join(current)
                    if len(word) > 1:
                        tokens.append(word)
                    current = []
                tokens.append(char)
                current_type = 'cn'
            elif char.isalnum():
                if current_type == 'cn':
                    current = []
                current.append(char)
                current_type = 'en'
            else:
                if current and current_type == 'en':
                    word = ''.join(current)
                    if len(word) > 1:
                        tokens.append(word)
                current = []
                current_type = None

        if current and current_type == 'en':
            word = ''.join(current)
            if len(word) > 1:
                tokens.append(word)

        return tokens

    def _hash_token(self, token: str, seed: int = 0) -> int:
        """多重哈希"""
        h = seed
        for c in token:
            h = (h * 31 + ord(c)) % self._dim
        return h

    def embed(self, text: str) -> List[float]:
        tokens = self._tokenize(text)
        if not tokens:
            return [0.0] * self._dim

        vector = [0.0] * self._dim
        tf = {}
        for token in tokens:
            tf[token] = tf.get(token, 0) + 1

        # 使用多重哈希减少冲突
        for token, count in tf.items():
            weight = (count / len(tokens)) * self.idf.get(token, 1.0)
            for seed in range(3):
                idx = self._hash_token(token, seed)
                vector[idx] += weight / 3

        # L2 归一化
        norm = math.sqrt(sum(x*x for x in vector))
        if norm > 0:
            vector = [x / norm for x in vector]

        return vector

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return [self.embed(t) for t in texts]

    def update_idf(self, documents: List[str]):
        """更新 IDF"""
        self.doc_count = len(documents)
        doc_freq = {}
        for doc in documents:
            tokens = set(self._tokenize(doc))
            for token in tokens:
                doc_freq[token] = doc_freq.get(token, 0) + 1
        for token, freq in doc_freq.items():
            self.idf[token] = math.log(self.doc_count / (freq + 1)) + 1


def get_embedder(backend: str = "auto", **kwargs) -> EmbeddingProvider:
    """获取嵌入器

    Args:
        backend: "sentence-transformers", "ollama", "fallback", "auto"
    """
    if backend == "auto":
        # 尝试按优先级加载
        try:
            embedder = SentenceTransformerEmbedding(**kwargs)
            embedder._load_model()  # 测试是否可用
            return embedder
        except (ImportError, Exception):
            pass

        try:
            embedder = OllamaEmbedding(**kwargs)
            embedder.embed("test")  # 测试是否可用
            return embedder
        except Exception:
            pass

        return FallbackEmbedding(**kwargs)

    elif backend == "sentence-transformers":
        return SentenceTransformerEmbedding(**kwargs)
    elif backend == "ollama":
        return OllamaEmbedding(**kwargs)
    else:
        return FallbackEmbedding(**kwargs)


def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    """余弦相似度"""
    dot = sum(a * b for a, b in zip(v1, v2))
    norm1 = math.sqrt(sum(a * a for a in v1))
    norm2 = math.sqrt(sum(b * b for b in v2))
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)
