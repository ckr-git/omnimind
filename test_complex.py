"""Omnimind 复杂场景测试"""

from skynet.core.mind import Omnimind
from skynet.knowledge.base_knowledge import get_all_knowledge, get_causal_pairs
from skynet.knowledge.modern_knowledge import get_all_modern_knowledge


def create_mind():
    mind = Omnimind(dim=64)
    for fact in get_all_knowledge():
        mind.learn(fact, 0.8)
    for fact in get_all_modern_knowledge():
        mind.learn(fact, 0.9)
    for cause, effect, strength in get_causal_pairs():
        mind.causal.add_cause_effect(cause, effect, strength)
    return mind


def test(mind, query, desc=""):
    print(f"\n[{desc}]")
    print(f"Q: {query}")
    resp = mind.think(query)
    print(f"A: {resp}")
    return resp


def main():
    print("=" * 60)
    print("  OMNIMIND 复杂场景测试")
    print("=" * 60)

    mind = create_mind()

    # 1. 多轮对话上下文
    print("\n" + "=" * 40)
    print("测试1: 多轮对话上下文")
    print("=" * 40)
    test(mind, "北京是哪个国家的首都？", "首次提问")
    test(mind, "它有多少人口？", "指代消解")
    test(mind, "那上海呢？", "话题延续")

    # 2. 数学计算
    print("\n" + "=" * 40)
    print("测试2: 数学计算")
    print("=" * 40)
    test(mind, "25 * 4 等于多少？", "乘法")
    test(mind, "100 / 5 = ?", "除法")
    test(mind, "2的10次方是多少？", "幂运算")

    # 3. 因果推理
    print("\n" + "=" * 40)
    print("测试3: 因果推理")
    print("=" * 40)
    test(mind, "如果水加热到100度会怎样？", "条件推理")
    test(mind, "为什么冰会融化？", "因果解释")

    # 4. 知识检索
    print("\n" + "=" * 40)
    print("测试4: 知识检索")
    print("=" * 40)
    test(mind, "什么是人工智能？", "定义查询")
    test(mind, "地球绕太阳转一圈需要多长时间？", "事实查询")
    test(mind, "蜜蜂采蜜是为了什么？", "目的查询")

    # 5. 学习与记忆
    print("\n" + "=" * 40)
    print("测试5: 学习与记忆")
    print("=" * 40)
    mind.learn("Claude是Anthropic开发的AI助手", 1.0)
    test(mind, "Claude是什么？", "学习后查询")
    mind.learn("Rust是一种系统编程语言，注重安全性", 1.0)
    test(mind, "Rust有什么特点？", "特点查询")

    # 6. 英文问答
    print("\n" + "=" * 40)
    print("测试6: 英文问答")
    print("=" * 40)
    test(mind, "What is machine learning?", "英文定义")
    test(mind, "How many planets are in the solar system?", "英文事实")

    # 7. 边界测试
    print("\n" + "=" * 40)
    print("测试7: 边界测试")
    print("=" * 40)
    test(mind, "", "空输入")
    test(mind, "？", "单字符")
    test(mind, "asdfghjkl", "无意义输入")

    print("\n" + "=" * 60)
    print("  测试完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
