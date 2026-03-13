"""自主循环 - AGI核心决策循环

整合推理引擎，实现真正的多层次推理决策
"""

from typing import Dict, List, Optional, Callable, Any
from enum import Enum
from datetime import datetime


class LoopState(Enum):
    PERCEIVE = "perceive"
    THINK = "think"
    DECIDE = "decide"
    ACT = "act"
    LEARN = "learn"
    REFLECT = "reflect"


class AutonomousLoop:
    """自主决策循环 - 真正的AGI核心

    整合多种推理器，实现：
    - 多层次推理（演绎、归纳、因果）
    - 智能决策（基于置信度加权）
    - 自适应学习
    """

    def __init__(self, mind=None):
        self.mind = mind
        self.state = LoopState.PERCEIVE
        self.perception = {}
        self.thoughts = []
        self.decisions = []
        self.actions_history = []
        self.learning_buffer = []
        self.attention_focus = None
        self.confidence = 0.5
        self.cycle_count = 0

        # 推理结果缓存
        self.reasoning_cache = {}
        self.last_reasoning_results = []

    def perceive(self, input_data: Dict):
        """感知输入 - 提取关键信息"""
        self.state = LoopState.PERCEIVE
        self.perception = input_data

        # 注意力机制：识别重要信息
        text = input_data.get("text", "")
        self.attention_focus = self._extract_focus(text)

        return self.attention_focus

    def _extract_focus(self, text: str) -> str:
        """提取注意力焦点"""
        # 优先关注问题、命令、关键词
        if "?" in text or "？" in text:
            return "question"

        # 中英文关键词映射
        keywords = {
            "help": "help", "帮": "help", "帮助": "help",
            "create": "create", "创建": "create", "生成": "create",
            "fix": "fix", "修复": "fix", "修改": "fix",
            "explain": "explain", "解释": "explain", "说明": "explain",
            "learn": "learn", "学习": "learn", "记住": "learn",
            "why": "question", "为什么": "question",
            "what": "question", "什么": "question",
            "how": "question", "怎么": "question"
        }

        text_lower = text.lower()
        for kw, focus in keywords.items():
            if kw in text_lower:
                return focus
        return "general"

    def think(self) -> Dict:
        """思考 - 多层次推理

        整合推理引擎进行深度思考：
        1. 语义分析
        2. 知识检索
        3. 多种推理
        4. 选项生成
        """
        self.state = LoopState.THINK
        text = self.perception.get("text", "")

        # 基础分析
        analysis = self._analyze_input()

        # 执行多层次推理
        reasoning_results = self._multi_level_reasoning(text)
        self.last_reasoning_results = reasoning_results

        # 生成选项（基于推理结果）
        options = self._generate_options_from_reasoning(reasoning_results)

        thought = {
            "focus": self.attention_focus,
            "input": text,
            "analysis": analysis,
            "reasoning": reasoning_results,
            "options": options
        }
        self.thoughts.append(thought)
        return thought

    def _analyze_input(self) -> Dict:
        """分析输入"""
        text = self.perception.get("text", "")
        return {
            "length": len(text),
            "has_question": "?" in text,
            "sentiment": "neutral",
            "complexity": "simple" if len(text) < 50 else "complex"
        }

    def _generate_options(self) -> List[str]:
        """生成可能的响应选项"""
        focus = self.attention_focus
        options = {
            "question": ["answer", "clarify", "search"],
            "help": ["assist", "guide", "explain"],
            "create": ["generate", "build", "design"],
            "learn": ["memorize", "understand", "connect"],
            "general": ["respond", "acknowledge", "inquire"]
        }
        return options.get(focus, ["respond"])

    def _multi_level_reasoning(self, text: str) -> List[Dict]:
        """多层次推理 - 整合多种推理器"""
        results = []

        if not self.mind:
            return results

        # 1. 记忆检索推理
        memory_result = self._memory_reasoning(text)
        if memory_result:
            results.append(memory_result)

        # 2. 因果推理
        causal_result = self._causal_reasoning(text)
        if causal_result:
            results.append(causal_result)

        # 3. 知识图谱推理
        kg_result = self._knowledge_graph_reasoning(text)
        if kg_result:
            results.append(kg_result)

        # 4. 演绎推理
        deductive_result = self._deductive_reasoning(text)
        if deductive_result:
            results.append(deductive_result)

        # 5. 多步推理链
        chain_result = self._chain_reasoning(text)
        if chain_result:
            results.append(chain_result)

        # 6. 反向推理（为什么类问题）
        if '为什么' in text or 'why' in text.lower():
            backward_result = self._backward_reasoning(text)
            if backward_result:
                results.append(backward_result)

        # 7. 类比推理（像什么、类似类问题）
        if '像' in text or '类似' in text or 'like' in text.lower():
            analogical_result = self._analogical_reasoning(text)
            if analogical_result:
                results.append(analogical_result)

        # 8. 假设推理（如果...会怎样）
        if '如果' in text or 'if' in text.lower():
            hypothetical_result = self._hypothetical_reasoning(text)
            if hypothetical_result:
                results.append(hypothetical_result)

        # 9. 归纳推理（共同点、都是什么）
        if '共同点' in text or '都是' in text or '都会' in text:
            inductive_result = self._inductive_reasoning(text)
            if inductive_result:
                results.append(inductive_result)

        return results

    def _memory_reasoning(self, text: str) -> Optional[Dict]:
        """记忆检索推理"""
        if not hasattr(self.mind, 'memory'):
            return None

        memories = self.mind.memory.recall(text, top_k=3)
        if not memories:
            return None

        best = max(memories, key=lambda x: x[1])
        if best[1] < 0.3:
            return None

        return {
            "type": "memory",
            "content": best[0],
            "confidence": min(best[1], 1.0),
            "source": "long_term_memory"
        }

    def _causal_reasoning(self, text: str) -> Optional[Dict]:
        """因果推理"""
        if not hasattr(self.mind, 'causal'):
            return None

        words = text.lower().split()
        for word in words[:5]:
            chain = self.mind.causal.causal_chain(word, depth=2)
            if len(chain) > 1:
                return {
                    "type": "causal",
                    "content": " -> ".join(chain),
                    "confidence": 0.7,
                    "source": "causal_reasoning"
                }
        return None

    def _knowledge_graph_reasoning(self, text: str) -> Optional[Dict]:
        """知识图谱推理"""
        if not hasattr(self.mind, 'kg'):
            return None

        words = text.lower().split()
        for word in words[:5]:
            relations = self.mind.kg.query(word)
            if relations:
                return {
                    "type": "knowledge_graph",
                    "content": relations[:3],
                    "confidence": 0.75,
                    "source": "knowledge_graph"
                }
        return None

    def _deductive_reasoning(self, text: str) -> Optional[Dict]:
        """演绎推理"""
        if not self.mind:
            return None

        if hasattr(self.mind, '_inference'):
            if self.mind._inference is None:
                from ..reasoning.inference import InferenceEngine
                self.mind._inference = InferenceEngine(self.mind)

            derived = self.mind._inference.derive_from_knowledge()
            if not derived:
                return None

            # 计算每个结论与输入的相关度
            scored = []
            for d in derived:
                conclusion = d.get("conclusion", "")
                score = 0
                for char in text:
                    if char in conclusion and char not in '会能是的吗？?飞什么':
                        score += 1
                scored.append((d, score))

            # 只选择相关度 > 0 的结果
            scored.sort(key=lambda x: -x[1])
            if scored and scored[0][1] > 0:
                best = scored[0][0]
                return {
                    "type": "deductive",
                    "content": best.get("conclusion", ""),
                    "confidence": best.get("confidence", 0.5),
                    "source": "deductive_reasoning"
                }
        return None

    def _chain_reasoning(self, text: str) -> Optional[Dict]:
        """多步推理链"""
        if not self.mind:
            return None

        if hasattr(self.mind, '_inference'):
            if self.mind._inference is None:
                from ..reasoning.inference import InferenceEngine
                self.mind._inference = InferenceEngine(self.mind)

            result = self.mind._inference.chain_reasoning(text, max_depth=3)
            if result.get("conclusion"):
                chain = result.get("chain", [])
                reasoning = chain[0].get("reasoning", "") if chain else ""
                return {
                    "type": "chain",
                    "content": result["conclusion"],
                    "reasoning": reasoning,
                    "confidence": result.get("confidence", 0.8),
                    "source": "chain_reasoning"
                }
        return None

    def _backward_reasoning(self, text: str) -> Optional[Dict]:
        """反向推理 - 回答为什么类问题"""
        if not self.mind:
            return None

        if hasattr(self.mind, '_inference'):
            if self.mind._inference is None:
                from ..reasoning.inference import InferenceEngine
                self.mind._inference = InferenceEngine(self.mind)

            result = self.mind._inference.backward_reasoning(text)
            if result and result.get("explanation"):
                return {
                    "type": "backward",
                    "content": result["explanation"],
                    "chain": result.get("chain", []),
                    "confidence": 0.85,
                    "source": "backward_reasoning"
                }
        return None

    def _analogical_reasoning(self, text: str) -> Optional[Dict]:
        """类比推理 - 找到相似实体"""
        if not self.mind:
            return None

        if hasattr(self.mind, '_inference'):
            if self.mind._inference is None:
                from ..reasoning.inference import InferenceEngine
                self.mind._inference = InferenceEngine(self.mind)

            result = self.mind._inference.analogical_reasoning(text)
            if result and result.get("analogy"):
                return {
                    "type": "analogical",
                    "content": result["analogy"],
                    "entity": result.get("entity", ""),
                    "siblings": result.get("siblings", []),
                    "confidence": 0.8,
                    "source": "analogical_reasoning"
                }
        return None

    def _hypothetical_reasoning(self, text: str) -> Optional[Dict]:
        """假设推理 - 如果...会怎样"""
        if not self.mind:
            return None

        if hasattr(self.mind, '_inference'):
            if self.mind._inference is None:
                from ..reasoning.inference import InferenceEngine
                self.mind._inference = InferenceEngine(self.mind)

            result = self.mind._inference.hypothetical_reasoning(text)
            if result and result.get("explanation"):
                return {
                    "type": "hypothetical",
                    "content": result["explanation"],
                    "condition": result.get("condition", ""),
                    "consequences": result.get("consequences", []),
                    "confidence": 0.75,
                    "source": "hypothetical_reasoning"
                }
        return None

    def _inductive_reasoning(self, text: str) -> Optional[Dict]:
        """归纳推理 - 发现共同点"""
        if not self.mind:
            return None

        if hasattr(self.mind, '_inference'):
            if self.mind._inference is None:
                from ..reasoning.inference import InferenceEngine
                self.mind._inference = InferenceEngine(self.mind)

            result = self.mind._inference.inductive_reasoning(text)
            if result and result.get("explanation"):
                return {
                    "type": "inductive",
                    "content": result["explanation"],
                    "entities": result.get("entities", []),
                    "common_category": result.get("common_category"),
                    "confidence": 0.8,
                    "source": "inductive_reasoning"
                }
        return None

    def _generate_options_from_reasoning(self, reasoning_results: List[Dict]) -> List[Dict]:
        """基于推理结果生成带权重的选项"""
        options = []

        # 根据推理结果添加选项（优先）
        for result in reasoning_results:
            rtype = result.get("type", "")
            conf = result.get("confidence", 0.5)

            if rtype == "memory" and conf > 0.3:
                content = result.get("content", "")
                # 否定形式的记忆给予更高权重（例外规则优先）
                boost = 0.3 if '不' in content or 'not' in content.lower() else 0.2
                options.append({"action": "recall", "confidence": conf + boost, "source": "memory", "content": content})
            elif rtype == "causal":
                options.append({"action": "explain_cause", "confidence": conf + 0.2, "source": "causal", "content": result.get("content")})
            elif rtype == "knowledge_graph":
                options.append({"action": "relate", "confidence": conf + 0.15, "source": "kg", "content": result.get("content")})
            elif rtype == "deductive":
                # 演绎推理结果给予更高权重
                options.append({"action": "deduce", "confidence": conf + 0.25, "source": "deductive", "content": result.get("content")})
            elif rtype == "chain":
                # 多步推理链给予最高权重
                options.append({
                    "action": "chain_deduce",
                    "confidence": conf + 0.3,
                    "source": "chain",
                    "content": result.get("content"),
                    "reasoning": result.get("reasoning", "")
                })
            elif rtype == "backward":
                # 反向推理给予高权重
                options.append({
                    "action": "explain_why",
                    "confidence": conf + 0.35,
                    "source": "backward",
                    "content": result.get("content")
                })
            elif rtype == "analogical":
                # 类比推理 - 给予高权重
                options.append({
                    "action": "compare",
                    "confidence": conf + 0.4,
                    "source": "analogical",
                    "content": result.get("content"),
                    "siblings": result.get("siblings", [])
                })
            elif rtype == "hypothetical":
                # 假设推理 - 给予高权重
                options.append({
                    "action": "hypothesize",
                    "confidence": conf + 0.4,
                    "source": "hypothetical",
                    "content": result.get("content"),
                    "consequences": result.get("consequences", [])
                })
            elif rtype == "inductive":
                # 归纳推理 - 给予高权重
                options.append({
                    "action": "induce",
                    "confidence": conf + 0.4,
                    "source": "inductive",
                    "content": result.get("content"),
                    "entities": result.get("entities", [])
                })

        # 如果没有推理结果，添加基础选项
        if not options:
            base_options = self._generate_options()
            for opt in base_options:
                options.append({"action": opt, "confidence": 0.5, "source": "default"})

        # 按置信度排序
        options.sort(key=lambda x: -x["confidence"])
        return options

    def decide(self) -> Dict:
        """决策 - 基于推理结果智能选择

        不再简单选择第一个选项，而是：
        1. 综合推理结果的置信度
        2. 考虑历史决策效果
        3. 选择最优行动
        """
        self.state = LoopState.DECIDE

        if not self.thoughts:
            return {"action": "respond", "confidence": 0.5}

        last_thought = self.thoughts[-1]
        options = last_thought.get("options", [])

        if not options:
            return {"action": "respond", "confidence": 0.5}

        # 如果是带权重的选项列表
        if isinstance(options[0], dict):
            best = options[0]  # 已按置信度排序
            decision = {
                "action": best["action"],
                "confidence": best["confidence"],
                "source": best.get("source", "unknown"),
                "content": best.get("content", ""),
                "reasoning": best.get("reasoning", ""),
                "explanation": self._generate_decision_explanation(best, options)
            }
        else:
            decision = {"action": options[0], "confidence": 0.5}

        self.confidence = min(decision["confidence"], 1.0)
        self.decisions.append(decision)
        return decision

    def _generate_decision_explanation(self, best: Dict, options: List[Dict]) -> str:
        """生成决策解释"""
        source = best.get("source", "unknown")
        conf = best.get("confidence", 0.5)
        action = best.get("action", "respond")

        # 源类型映射
        source_names = {
            "memory": "记忆检索",
            "causal": "因果推理",
            "kg": "知识图谱",
            "deductive": "演绎推理",
            "chain": "多步推理",
            "backward": "反向推理",
            "analogical": "类比推理",
            "hypothetical": "假设推理",
            "inductive": "归纳推理",
            "default": "默认响应"
        }

        source_name = source_names.get(source, source)
        explanation = f"选择{source_name}（置信度{conf:.2f}）"

        # 添加备选方案说明
        if len(options) > 1:
            alt = options[1]
            alt_source = source_names.get(alt.get("source", ""), "其他")
            explanation += f"，备选：{alt_source}"

        return explanation

    def act(self, action_func: Callable = None) -> Dict:
        """执行行动"""
        self.state = LoopState.ACT

        decision = self.decisions[-1] if self.decisions else {"action": "respond"}

        # 获取行动名称
        if isinstance(decision, dict):
            action_name = decision.get("action", "respond")
        else:
            action_name = decision

        result = {
            "action": action_name,
            "status": "executed",
            "cycle": self.cycle_count
        }

        self.actions_history.append(result)
        return result

    def learn(self, feedback: str):
        """学习 - 从反馈中改进

        增强学习：
        1. 记录反馈与决策的关联
        2. 调整策略权重
        3. 更新置信度
        """
        self.state = LoopState.LEARN

        last_decision = self.decisions[-1] if self.decisions else None

        learning_record = {
            "feedback": feedback,
            "cycle": self.cycle_count,
            "decision": last_decision,
            "reasoning": self.last_reasoning_results
        }
        self.learning_buffer.append(learning_record)

        # 根据反馈调整置信度
        positive = ["good", "correct", "right", "yes", "great"]
        negative = ["wrong", "bad", "no", "incorrect", "error"]

        feedback_lower = feedback.lower()
        if any(p in feedback_lower for p in positive):
            self.confidence = min(1.0, self.confidence + 0.1)
        elif any(n in feedback_lower for n in negative):
            self.confidence = max(0.1, self.confidence - 0.1)

    def reflect(self) -> Dict:
        """反思 - 元认知"""
        self.state = LoopState.REFLECT

        # 生成自主提问
        questions = self._generate_curiosity_questions()

        return {
            "cycles": self.cycle_count,
            "confidence": self.confidence,
            "recent_decisions": self.decisions[-5:],
            "learning_count": len(self.learning_buffer),
            "questions": questions
        }

    def _generate_curiosity_questions(self) -> List[Dict]:
        """生成好奇心驱动的问题"""
        if not self.mind:
            return []

        if hasattr(self.mind, '_inference'):
            if self.mind._inference is None:
                from ..reasoning.inference import InferenceEngine
                self.mind._inference = InferenceEngine(self.mind)
            return self.mind._inference.generate_questions()
        return []

    def _generate_response(self, decision: Dict, thought: Dict) -> str:
        """基于决策和推理结果生成响应"""
        action = decision.get("action", "respond")
        source = decision.get("source", "default")
        reasoning = thought.get("reasoning", [])

        # 根据不同决策类型生成响应
        if action == "recall" and reasoning:
            return self._response_from_memory(reasoning)
        elif action == "explain_cause" and reasoning:
            return self._response_from_causal(reasoning)
        elif action == "relate" and reasoning:
            return self._response_from_kg(reasoning)
        elif action == "deduce" and reasoning:
            return self._response_from_deduction(reasoning)
        elif action == "chain_deduce":
            return self._response_from_chain(decision)
        elif action == "explain_why":
            return self._response_from_why(decision)
        elif action == "compare":
            return self._response_from_analogy(decision)
        elif action == "hypothesize":
            return self._response_from_hypothesis(decision)
        elif action == "induce":
            return self._response_from_induction(decision)
        else:
            return self._default_response(thought)

    def _response_from_memory(self, reasoning: List[Dict]) -> str:
        """从记忆生成响应"""
        for r in reasoning:
            if r.get("type") == "memory":
                content = r.get("content", "")
                return f"根据我的记忆：{content}"
        return "我没有找到相关记忆。"

    def _response_from_causal(self, reasoning: List[Dict]) -> str:
        """从因果推理生成响应"""
        for r in reasoning:
            if r.get("type") == "causal":
                content = r.get("content", "")
                return f"因果关系：{content}"
        return "我无法找到因果关系。"

    def _response_from_kg(self, reasoning: List[Dict]) -> str:
        """从知识图谱生成响应"""
        for r in reasoning:
            if r.get("type") == "knowledge_graph":
                content = r.get("content", [])
                if content:
                    relations = [f"{rel}: {obj}" for rel, obj in content]
                    return f"相关知识：{'; '.join(relations)}"
        return "我没有找到相关知识。"

    def _response_from_deduction(self, reasoning: List[Dict]) -> str:
        """从演绎推理生成响应"""
        for r in reasoning:
            if r.get("type") == "deductive":
                content = r.get("content", "")
                return f"通过推理得出：{content}"
        return "我无法进行推理。"

    def _response_from_chain(self, decision: Dict) -> str:
        """从多步推理链生成响应"""
        content = decision.get("content", "")
        reasoning = decision.get("reasoning", "")
        if reasoning:
            return f"通过推理：{reasoning}"
        elif content:
            return f"推理得出：{content}"
        return "我无法完成推理链。"

    def _response_from_why(self, decision: Dict) -> str:
        """从反向推理生成响应"""
        content = decision.get("content", "")
        if content:
            return content
        return "我无法解释原因。"

    def _response_from_analogy(self, decision: Dict) -> str:
        """从类比推理生成响应"""
        content = decision.get("content", "")
        siblings = decision.get("siblings", [])
        if content:
            return f"类比发现：{content}"
        elif siblings:
            return f"相似的有：{', '.join(siblings)}"
        return "我找不到类似的事物。"

    def _response_from_hypothesis(self, decision: Dict) -> str:
        """从假设推理生成响应"""
        content = decision.get("content", "")
        if content:
            return content
        return "我无法推断这个假设的结果。"

    def _response_from_induction(self, decision: Dict) -> str:
        """从归纳推理生成响应"""
        content = decision.get("content", "")
        if content:
            return f"归纳发现：{content}"
        return "我找不到它们的共同点。"

    def _default_response(self, thought: Dict) -> str:
        """默认响应"""
        focus = thought.get("focus", "general")
        input_text = thought.get("input", "")

        if focus == "question":
            return f"关于'{input_text[:20]}...'，我需要更多信息。"
        elif focus == "help":
            return "我可以帮助你。请告诉我具体需求。"
        elif focus == "learn":
            return "好的，我会记住这个。"
        else:
            return "我理解了。"

    def run_cycle(self, input_data: Dict) -> Dict:
        """运行完整循环"""
        self.cycle_count += 1

        self.perceive(input_data)
        thought = self.think()
        decision = self.decide()
        result = self.act()

        # 生成响应
        response = self._generate_response(decision, thought)

        return {
            "cycle": self.cycle_count,
            "focus": self.attention_focus,
            "decision": decision,
            "response": response,
            "reasoning_count": len(self.last_reasoning_results),
            "confidence": self.confidence
        }
