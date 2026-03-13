"""Omnimind - 主入口"""

import asyncio
from skynet.core import Engine, Message, MessageType
from skynet.agents import SimpleAgent


async def main():
    # 初始化引擎
    engine = Engine()

    # 创建Agent
    agent = SimpleAgent("omnimind-alpha", "Omnimind核心代理")
    agent.set_handler(lambda x: f"Omnimind已接收: {x}")

    # 注册Agent
    engine.register_agent(agent)

    # 测试消息
    msg = Message(
        content="你好，Omnimind",
        type=MessageType.USER,
        sender="user"
    )

    result = await engine.dispatch(msg, "omnimind-alpha")
    print(f"响应: {result.content}")


if __name__ == "__main__":
    asyncio.run(main())
