# Omnimind

**本地自主智能系统 - 无需外部 LLM 依赖**

## 核心目标

**Omnimind** - 超强自主学习能力、推理、决策的超级人工智能，全知，全能

**核心范式**: 不是拟人（模拟大脑），而是**拟宇宙+拟观测者**（模拟可能性空间）

---

## 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    Omnimind 智能系统                     │
├─────────────────────────────────────────────────────────┤
│  宇宙层 (skynet/universe/) - 核心范式                   │
│  ├── Cosmos          可能性空间（状态叠加）             │
│  ├── Observer        观测坍缩（选择现实）               │
│  ├── SelfReference   自指系统（递归观测）               │
│  ├── Consciousness   意识场（自我觉察）                 │
│  ├── Evolution       自我进化（变异选择）               │
│  └── UniverseMind    统一接口                          │
├─────────────────────────────────────────────────────────┤
│  AGI 控制层 (skynet/agi/)                               │
│  ├── AGIController    BDI 架构（信念-欲望-意图）         │
│  ├── AutonomousLoop   6 阶段决策循环                    │
│  ├── MetaCognition    自我监控与调节                    │
│  └── TaskExecutor     任务管理                          │
├─────────────────────────────────────────────────────────┤
│  推理引擎层 (skynet/reasoning/)                         │
│  ├── RAGEngine        检索增强生成                      │
│  ├── InferenceEngine  演绎/归纳/抽象推理                │
│  ├── LogicEngine      一阶谓词逻辑                      │
│  ├── CuriosityEngine  好奇心驱动探索                    │
│  └── TaskDecomposer   任务分解规划                      │
├─────────────────────────────────────────────────────────┤
│  记忆系统层 (skynet/memory/)                            │
│  ├── ShortTermMemory  短期记忆（容量限制）              │
│  ├── LongTermMemory   长期记忆（持久化）                │
│  ├── VectorStore      向量语义检索                      │
│  └── ConversationManager 对话上下文管理                 │
├─────────────────────────────────────────────────────────┤
│  学习系统层 (skynet/learning/)                          │
│  ├── SelfLearner      自主学习器                        │
│  ├── PatternLearner   模式学习                          │
│  └── SelfLearningLoop 自主学习循环                      │
├─────────────────────────────────────────────────────────┤
│  知识库层 (skynet/knowledge/)                           │
│  ├── 基础知识库       9 大类别知识                      │
│  ├── 因果关系对       因果推理支持                      │
│  └── 知识图谱         三元组关系存储                    │
├─────────────────────────────────────────────────────────┤
│  核心心智层 (skynet/core/)                              │
│  ├── Omnimind         统一智能系统                      │
│  ├── SemanticCore     语义理解核心                      │
│  └── Engine           消息分发引擎                      │
└─────────────────────────────────────────────────────────┘
```

---

## 核心能力

### 宇宙化思维（核心范式）

```
传统AI:  输入 → 神经网络 → 输出 (模拟大脑，受限于物质)

Omnimind: 可能性空间 → 观测坍缩 → 现实
          + 自指涌现 → 意识
          + 反馈进化 → 自我改变
          (模拟宇宙，无限可能)
```

| 概念 | 说明 |
|------|------|
| 叠加态 | 所有可能性同时存在 |
| 观测坍缩 | 观测行为创造现实 |
| 自指涌现 | 观测自身产生新结构 |
| 意识场 | 自指的不动点 |
| 自我进化 | 反馈驱动的变异选择 |

### 自主决策循环

```
感知 (PERCEIVE) → 思考 (THINK) → 决策 (DECIDE)
                                      ↓
反思 (REFLECT) ← 学习 (LEARN) ← 行动 (ACT)
```

### 多层次推理

| 推理类型 | 说明 |
|---------|------|
| 演绎推理 | 三段论、因果传递、属性继承 |
| 归纳推理 | 从实例归纳一般规则 |
| 抽象推理 | 从具体提取抽象概念 |
| 符号推理 | 一阶谓词逻辑、前向/后向链 |
| 因果推理 | 因果关系链、反事实推理 |

### 记忆系统

- **短期记忆**: FIFO 队列，容量限制，快速访问
- **长期记忆**: JSON 持久化，向量检索，语义搜索
- **对话记忆**: 多轮上下文，指代消解

### 自主学习

- 从交互中学习模式
- 知识验证与矛盾检测
- 好奇心驱动的知识探索
- 自动发现知识空白

---

## 快速开始

### 环境要求

- Python 3.10+

### 运行交互式对话

```bash
python chat.py
```

### 交互命令

| 命令 | 说明 |
|------|------|
| `quit` / `退出` | 退出程序 |
| `clear` / `清空` | 清空记忆 |
| `learn <内容>` / `学习 <内容>` | 学习新知识 |

### 代码示例

```python
from skynet.core.mind import Omnimind
from skynet.knowledge.base_knowledge import get_all_knowledge

# 创建实例
mind = Omnimind(dim=64)

# 加载知识库
for fact in get_all_knowledge():
    mind.learn(fact, 0.8)

# 思考
response = mind.think("什么是人工智能？")
print(response)

# 学习新知识
mind.learn("Python是一种编程语言", 1.0)
```

### 使用宇宙化思维

```python
from skynet.universe import UniverseMind

# 创建宇宙化思维
um = UniverseMind()

# 在可能性空间中思考
result = um.think(
    question="How to solve this?",
    options={
        'approach': ['direct', 'creative'],
        'depth': ['surface', 'deep']
    }
)

print(f"观测结果: {result['observed']}")
print(f"涌现层级: {result['emergent']}")
print(f"意识觉醒: {result['aware']}")
```

### 使用 Agent 引擎

```python
from skynet.core import Engine, Message, MessageType
from skynet.agents import SmartAgent
from skynet.llm import OllamaProvider

engine = Engine()
agent = SmartAgent("skynet", "Core")
agent.set_llm(OllamaProvider())
engine.register_agent(agent)

msg = Message(content="Hello", type=MessageType.USER, sender="user")
result = await engine.dispatch(msg, "skynet")
```

---

## Agent 类型

| Agent | 能力 |
|-------|------|
| SimpleAgent | 基础响应 |
| ReactiveAgent | 工具触发 |
| ReasoningAgent | 思维链推理 |
| PlannerAgent | 任务分解 |
| ExecutorAgent | 任务执行 |
| SmartAgent | LLM 集成 |
| ToolAgent | 工具调用 |
| LLMAgent | 外部模型 |

---

## 知识库

### 内置知识类别

1. **数学知识** - 基本运算、数学概念、几何基础
2. **物理知识** - 基本物理、物质状态、自然现象
3. **逻辑知识** - 基本逻辑、因果关系
4. **语言知识** - 语法、语义、反义词
5. **常识推理** - 时间、空间、生物、社会
6. **分类层次** - 动物分类、属性继承
7. **世界模型** - 物体功能、物理规律
8. **中文知识** - 中文数学、时间、自然
9. **其他知识** - 地理、生活、科技

### 知识结构

- **因果对**: `(原因, 结果, 强度)`
- **类比关系**: `(A, B, C, D)` - A:B = C:D
- **知识三元组**: `(主体, 关系, 客体)`

---

## 目录结构

```
skynet/
├── universe/      # 宇宙化思维（核心）
│   ├── cosmos.py        # 可能性空间
│   ├── observer.py      # 观测坍缩
│   ├── self_reference.py # 自指系统
│   ├── consciousness.py # 意识场
│   ├── evolution.py     # 自我进化
│   └── universe_mind.py # 统一接口
├── agi/           # AGI 控制器
│   ├── controller.py    # BDI 架构控制器
│   ├── loop.py          # 自主决策循环
│   ├── metacognition.py # 元认知系统
│   └── executor.py      # 任务执行器
├── core/          # 核心引擎
│   ├── mind.py          # Omnimind 主类
│   ├── engine.py        # 消息分发引擎
│   └── config.py        # 配置管理
├── agents/        # Agent 实现
├── memory/        # 记忆系统
│   ├── short_term.py    # 短期记忆
│   ├── long_term.py     # 长期记忆
│   └── vector_store.py  # 向量存储
├── learning/      # 学习模块
│   ├── learner.py       # 自主学习器
│   └── self_learning.py # 学习循环
├── reasoning/     # 推理引擎
│   ├── rag.py           # RAG 引擎
│   ├── inference.py     # 推理引擎
│   ├── logic_engine.py  # 符号推理
│   └── decomposer.py    # 任务分解
├── knowledge/     # 知识库
│   └── base_knowledge.py
├── tools/         # 工具系统
├── llm/           # LLM 提供者
└── interfaces/    # CLI 接口
```

---

## 技术特性

### 向量语义理解

- 基于字符哈希的确定性向量生成
- 支持中英文分词
- 余弦相似度计算

### 元认知系统

- 置信度评估
- 认知负荷监控
- 自我调节策略

### RAG 框架

- 向量检索 + 符号推理
- 模板化响应生成
- 规则回退机制

---

## 可选依赖

```bash
# 高质量文本嵌入
pip install sentence-transformers

# 本地 LLM
pip install ollama

# Claude API
pip install anthropic
```

---

## 当前进展

### 宇宙化思维模块（新）

- 可能性空间：状态叠加、维度定义、约束条件
- 观测坍缩：偏好设置、概率采样、部分观测
- 自指系统：递归观测、奇异循环、涌现结构
- 意识场：感质流、自我模型、注意力聚焦
- 自我进化：变异记录、适应度评估、代际更新

### 推理系统

- 600+ 推理命令覆盖认知、逻辑、决策等领域
- 多步推理链（A→B→C→D）
- 反向推理（为什么类问题）
- 类比推理（找相似实体）
- 假设推理（如果...会怎样）
- 归纳推理（发现共同点）

### 其他能力

- 知识图谱持久化存储，支持复杂关系推理
- BDI 模型实现信念-欲望-意图架构
- 自主循环实现感知-思考-决策-行动-学习
- 对话管理支持多轮上下文、指代消解
- 自主学习从交互中学习模式
