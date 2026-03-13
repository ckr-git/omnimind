"""Omnimind 自动化测试脚本"""

from skynet.core.mind import Omnimind
from skynet.knowledge.base_knowledge import get_all_knowledge, get_causal_pairs
from skynet.knowledge.modern_knowledge import get_all_modern_knowledge


def create_mind():
    """创建并初始化 Omnimind"""
    mind = Omnimind(dim=64)

    # 加载知识库
    for fact in get_all_knowledge():
        mind.learn(fact, 0.8)

    for fact in get_all_modern_knowledge():
        mind.learn(fact, 0.9)

    for cause, effect, strength in get_causal_pairs():
        mind.causal.add_cause_effect(cause, effect, strength)

    return mind


def test_case(mind, input_text, expected_keywords=None, description=""):
    """测试单个用例"""
    print(f"\n{'='*50}")
    print(f"测试: {description}")
    print(f"输入: {input_text}")

    response = mind.think(input_text)
    print(f"输出: {response}")

    if expected_keywords:
        found = [kw for kw in expected_keywords if kw in response]
        missing = [kw for kw in expected_keywords if kw not in response]
        if missing:
            print(f"[警告] 缺少关键词: {missing}")
            return False, response
        print(f"[通过] 包含关键词: {found}")

    return True, response


def main():
    print("=" * 60)
    print("  OMNIMIND 自动化测试")
    print("=" * 60)

    mind = create_mind()
    print(f"\n[已加载知识库]")

    results = []

    # 测试1: 基础问候
    passed, resp = test_case(
        mind, "你好",
        expected_keywords=["你好", "Omnimind"],
        description="基础问候"
    )
    results.append(("基础问候", passed, resp))

    # 测试2: 自我介绍
    passed, resp = test_case(
        mind, "你是谁？",
        expected_keywords=["Omnimind"],
        description="自我介绍"
    )
    results.append(("自我介绍", passed, resp))

    # 测试3: 数学计算
    passed, resp = test_case(
        mind, "1+1等于多少？",
        expected_keywords=["2"],
        description="简单数学"
    )
    results.append(("简单数学", passed, resp))

    # 测试4: 常识问题
    passed, resp = test_case(
        mind, "太阳从哪个方向升起？",
        expected_keywords=["东"],
        description="常识问题"
    )
    results.append(("常识问题", passed, resp))

    # 测试5: 学习能力
    mind.learn("Python是一种编程语言", 1.0)
    passed, resp = test_case(
        mind, "Python是什么？",
        expected_keywords=["编程", "语言"],
        description="学习后查询"
    )
    results.append(("学习能力", passed, resp))

    # 测试6: 因果推理
    passed, resp = test_case(
        mind, "为什么会下雨？",
        description="因果推理"
    )
    results.append(("因果推理", passed, resp))

    # 汇总
    print("\n" + "=" * 60)
    print("  测试结果汇总")
    print("=" * 60)

    passed_count = sum(1 for _, p, _ in results if p)
    total = len(results)

    for name, passed, resp in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"  {status} - {name}")

    print(f"\n总计: {passed_count}/{total} 通过")

    return passed_count == total


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
