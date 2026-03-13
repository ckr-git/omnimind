"""测试套件 - 向量相似度、推理、记忆检索"""

import pytest
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestEmbeddings:
    """测试嵌入模块"""

    def test_fallback_embedding_basic(self):
        """测试回退嵌入基本功能"""
        from skynet.core.embeddings import FallbackEmbedding

        embedder = FallbackEmbedding(dim=128)
        vec = embedder.embed("hello world")

        assert len(vec) == 128
        assert isinstance(vec, list)
        assert all(isinstance(x, float) for x in vec)

    def test_fallback_embedding_chinese(self):
        """测试中文嵌入"""
        from skynet.core.embeddings import FallbackEmbedding

        embedder = FallbackEmbedding(dim=128)
        vec = embedder.embed("你好世界")

        assert len(vec) == 128
        # 非零向量
        assert sum(abs(x) for x in vec) > 0

    def test_cosine_similarity(self):
        """测试余弦相似度"""
        from skynet.core.embeddings import cosine_similarity

        # 相同向量相似度为1
        v1 = [1.0, 0.0, 0.0]
        assert abs(cosine_similarity(v1, v1) - 1.0) < 0.001

        # 正交向量相似度为0
        v2 = [0.0, 1.0, 0.0]
        assert abs(cosine_similarity(v1, v2)) < 0.001

        # 相反向量相似度为-1
        v3 = [-1.0, 0.0, 0.0]
        assert abs(cosine_similarity(v1, v3) + 1.0) < 0.001

    def test_similar_texts_have_higher_similarity(self):
        """测试相似文本有更高相似度"""
        from skynet.core.embeddings import FallbackEmbedding, cosine_similarity

        embedder = FallbackEmbedding(dim=128)

        v1 = embedder.embed("machine learning is great")
        v2 = embedder.embed("machine learning is awesome")
        v3 = embedder.embed("cooking recipes for dinner")

        sim_12 = cosine_similarity(v1, v2)
        sim_13 = cosine_similarity(v1, v3)

        # 相似文本应该有更高相似度
        assert sim_12 > sim_13

    def test_batch_embedding(self):
        """测试批量嵌入"""
        from skynet.core.embeddings import FallbackEmbedding

        embedder = FallbackEmbedding(dim=64)
        texts = ["hello", "world", "test"]
        vecs = embedder.embed_batch(texts)

        assert len(vecs) == 3
        assert all(len(v) == 64 for v in vecs)


class TestLogicEngine:
    """测试符号推理引擎"""

    def test_syllogism_socrates(self):
        """测试三段论：苏格拉底会死"""
        from skynet.reasoning.logic_engine import LogicEngine

        engine = LogicEngine()
        engine.add_fact("human", "socrates")
        engine.add_rule("mortality", [("human", "?X")], ("mortal", "?X"))

        new_facts = engine.forward_chain()

        assert len(new_facts) == 1
        assert engine.query("mortal", "socrates") is True

    def test_chain_reasoning(self):
        """测试链式推理"""
        from skynet.reasoning.logic_engine import LogicEngine

        engine = LogicEngine()
        engine.add_fact("animal", "dog")
        engine.add_rule("r1", [("animal", "?X")], ("living", "?X"))
        engine.add_rule("r2", [("living", "?X")], ("needs_food", "?X"))

        engine.forward_chain()

        assert engine.query("needs_food", "dog") is True

    def test_backward_chain(self):
        """测试后向链推理"""
        from skynet.reasoning.logic_engine import LogicEngine

        engine = LogicEngine()
        engine.add_fact("human", "plato")
        engine.add_rule("mortality", [("human", "?X")], ("mortal", "?X"))

        results = engine.backward_chain(("mortal", "plato"))
        assert len(results) > 0

    def test_multiple_facts(self):
        """测试多个事实"""
        from skynet.reasoning.logic_engine import LogicEngine

        engine = LogicEngine()
        engine.add_fact("human", "socrates")
        engine.add_fact("human", "plato")
        engine.add_fact("human", "aristotle")
        engine.add_rule("mortality", [("human", "?X")], ("mortal", "?X"))

        new_facts = engine.forward_chain()

        assert len(new_facts) == 3
        assert engine.query("mortal", "socrates")
        assert engine.query("mortal", "plato")
        assert engine.query("mortal", "aristotle")

    def test_nl_reasoning(self):
        """测试自然语言推理"""
        from skynet.reasoning.logic_engine import NLReasoner

        reasoner = NLReasoner()
        reasoner.tell("All humans are mortal")
        reasoner.tell("Socrates is a human")

        result = reasoner.ask("Is Socrates mortal?")
        assert "是" in result or "socrates" in result.lower()


class TestVectorStore:
    """测试向量存储"""

    def test_add_and_search(self):
        """测试添加和搜索"""
        import tempfile
        from skynet.memory.vector_store import VectorStore

        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            store = VectorStore(f.name, embedder="fallback")

        store.add("Python is a programming language")
        store.add("Java is also a programming language")
        store.add("Cooking is an art")

        results = store.search("programming", top_k=2)

        assert len(results) == 2
        # 编程相关的应该排在前面
        assert "programming" in results[0][0].content.lower()

    def test_threshold_filter(self):
        """测试相似度阈值过滤"""
        import tempfile
        from skynet.memory.vector_store import VectorStore

        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            store = VectorStore(f.name, embedder="fallback")

        store.add("machine learning algorithms")
        store.add("deep neural networks")

        # 高阈值应该过滤掉不相关结果
        results = store.search("cooking recipes", top_k=5, threshold=0.8)
        assert len(results) == 0


class TestBenchmarks:
    """功能基准测试"""

    def test_reasoning_benchmark(self):
        """推理基准"""
        from skynet.reasoning.logic_engine import LogicEngine

        engine = LogicEngine()

        # 设置知识
        for entity in ["cat", "dog", "bird"]:
            engine.add_fact("animal", entity)
        engine.add_rule("r1", [("animal", "?X")], ("living", "?X"))

        engine.forward_chain()

        # 验证所有动物都被推导为 living
        for entity in ["cat", "dog", "bird"]:
            assert engine.query("living", entity)

    def test_semantic_similarity_benchmark(self):
        """语义相似度基准"""
        from skynet.core.embeddings import FallbackEmbedding, cosine_similarity

        embedder = FallbackEmbedding(dim=128)

        pairs = [
            ("king", "queen", 0.3),
            ("cat", "dog", 0.2),
            ("python", "java", 0.2),
        ]

        for w1, w2, min_sim in pairs:
            v1 = embedder.embed(w1)
            v2 = embedder.embed(w2)
            sim = cosine_similarity(v1, v2)
            assert sim > min_sim, f"{w1}-{w2} sim={sim}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
