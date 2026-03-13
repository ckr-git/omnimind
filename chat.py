"""Omnimind 交互式入口"""

from skynet.core.mind import Omnimind
from skynet.knowledge.base_knowledge import get_all_knowledge, get_causal_pairs
from skynet.knowledge.modern_knowledge import get_all_modern_knowledge


def main():
    print("=" * 50)
    print("  OMNIMIND - 交互式对话")
    print("=" * 50)
    print("  命令: quit 退出 | clear 清空 | learn 学习")
    print("=" * 50)

    mind = Omnimind(dim=64)

    # 加载知识库
    print("\n[正在加载知识库...]")
    all_knowledge = get_all_knowledge()
    for fact in all_knowledge:
        mind.learn(fact, 0.8)

    # 加载现代知识
    modern_knowledge = get_all_modern_knowledge()
    for fact in modern_knowledge:
        mind.learn(fact, 0.9)

    # 加载因果关系
    for cause, effect, strength in get_causal_pairs():
        mind.causal.add_cause_effect(cause, effect, strength)

    total = len(all_knowledge) + len(modern_knowledge)
    print(f"[已加载 {total} 条知识] 准备就绪!\n")

    while True:
        try:
            user_input = input("你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见!")
            break

        if not user_input:
            continue

        if user_input.lower() in ["quit", "exit", "退出"]:
            print("Omnimind: 再见!")
            break

        if user_input.lower() in ["clear", "清空"]:
            mind = Omnimind(dim=64)
            print("[记忆已清空]\n")
            continue

        # 学习模式
        if user_input.startswith("learn ") or user_input.startswith("学习 "):
            fact = user_input.split(" ", 1)[1]
            mind.learn(fact, 1.0)
            print(f"Omnimind: 好的，我记住了: {fact}\n")
            continue

        response = mind.think(user_input)
        print(f"Omnimind: {response}\n")


if __name__ == "__main__":
    main()
