"""高级推理系统 - 多步推理、知识验证、自主提问"""

from typing import List, Dict, Tuple, Optional, Set
import re

class InferenceEngine:
    """推理引擎 - 从已知推导未知"""

    def __init__(self, mind):
        self.mind = mind
        self.inference_rules = []
        self.derived_facts = []
        self.deductive_rules = []
        self.exceptions = {}  # 例外规则
        self._init_deductive_rules()

    def add_exception(self, instance: str, property_name: str):
        """添加例外: 某实例不具有某属性"""
        key = instance.lower()
        if key not in self.exceptions:
            self.exceptions[key] = set()
        self.exceptions[key].add(property_name.lower())

    def _has_exception(self, instance: str, prop: str) -> bool:
        """检查是否有例外"""
        key = instance.lower()
        return key in self.exceptions and prop.lower() in self.exceptions[key]

    def _init_deductive_rules(self):
        """初始化演绎推理规则"""
        # 规则格式: (模式, 结论模板, 置信度)
        self.deductive_rules = [
            # 传递性: All A are B, X is A => X is B
            {
                "name": "syllogism",
                "patterns": [r"all (\w+) are (\w+)", r"(\w+) is (?:a |an )?(\w+)"],
                "derive": self._derive_syllogism
            },
            # 因果传递: A causes B, B causes C => A causes C
            {
                "name": "causal_chain",
                "patterns": [r"(\w+) causes (\w+)"],
                "derive": self._derive_causal_chain
            },
            # 属性继承: X is A, A has property P => X has property P
            {
                "name": "property_inherit",
                "patterns": [r"(\w+) is (?:a |an )?(\w+)", r"(\w+) (?:have|has|can) (\w+)"],
                "derive": self._derive_property
            },
            # 中文属性继承: X是Y, Y会Z => X会Z
            {
                "name": "chinese_property",
                "patterns": [],
                "derive": self._derive_chinese_property
            },
        ]

    def _derive_syllogism(self, facts: List[str]) -> List[Dict]:
        """三段论推理: All A are B, X is A => X is B"""
        derived = []
        all_rules = {}
        exceptions = set()

        for f in facts:
            # 检查否定形式 "X cannot Y"
            m_neg = re.search(r"(\w+?)s? cannot (\w+)", f.lower())
            if m_neg:
                # 存储单数形式
                inst = m_neg.group(1).rstrip('s')
                exceptions.add((inst, m_neg.group(2)))
                continue

            m = re.search(r"all (\w+?)s? (?:are|can) (\w+)", f.lower())
            if m:
                cat = m.group(1).rstrip('s')
                all_rules[cat] = m.group(2)

        # 提取 "X is A" 实例
        for f in facts:
            m = re.search(r"(?:a |an )?(\w+) is (?:a |an )?(\w+)", f.lower())
            if m:
                instance, category = m.group(1), m.group(2)
                cat_singular = category.rstrip('s')
                if cat_singular in all_rules:
                    prop = all_rules[cat_singular]
                    # 检查例外（单数形式）
                    inst_singular = instance.rstrip('s')
                    if (inst_singular, prop) in exceptions:
                        continue
                    if self._has_exception(instance, prop):
                        continue
                    conclusion = f"{instance.capitalize()} can {prop}"
                    derived.append({
                        "from": [f, f"All {cat_singular}s can {prop}"],
                        "conclusion": conclusion,
                        "confidence": 0.85,
                        "rule": "syllogism"
                    })
        return derived

    def _derive_causal_chain(self, facts: List[str]) -> List[Dict]:
        """因果链推理"""
        derived = []
        # 构建因果图
        causes = {}
        for f in facts:
            m = re.search(r"(\w+) causes (\w+)", f.lower())
            if m:
                causes[m.group(1)] = m.group(2)

        # 传递推理
        for a, b in list(causes.items()):
            if b in causes:
                c = causes[b]
                conclusion = f"{a.capitalize()} indirectly causes {c}"
                derived.append({
                    "from": [f"{a} causes {b}", f"{b} causes {c}"],
                    "conclusion": conclusion,
                    "confidence": 0.75,
                    "rule": "causal_chain"
                })
        return derived

    def _derive_property(self, facts: List[str]) -> List[Dict]:
        """属性继承推理"""
        derived = []
        category_props = {}
        exceptions = set()

        # 提取例外
        for f in facts:
            m_neg = re.search(r"(\w+?)s? cannot (\w+)", f.lower())
            if m_neg:
                inst = m_neg.group(1).rstrip('s')
                exceptions.add((inst, m_neg.group(2)))

        # 提取类别属性
        for f in facts:
            m = re.search(r"(\w+?)s? (?:can|have|has) (\w+)", f.lower())
            if m:
                cat = m.group(1).rstrip('s')
                prop = m.group(2)
                if cat not in category_props:
                    category_props[cat] = []
                category_props[cat].append(prop)

        # 提取实例并推导
        for f in facts:
            m = re.search(r"(?:a |an )?(\w+) is (?:a |an )?(\w+)", f.lower())
            if m:
                instance, category = m.group(1), m.group(2)
                cat_singular = category.rstrip('s')
                inst_singular = instance.rstrip('s')
                if cat_singular in category_props:
                    for prop in category_props[cat_singular]:
                        # 检查例外
                        if (inst_singular, prop) in exceptions:
                            continue
                        if self._has_exception(instance, prop):
                            continue
                        conclusion = f"{instance.capitalize()} can {prop}"
                        derived.append({
                            "from": [f, f"{cat_singular}s can {prop}"],
                            "conclusion": conclusion,
                            "confidence": 0.8,
                            "rule": "property_inherit"
                        })
        return derived

    def _derive_chinese_property(self, facts: List[str]) -> List[Dict]:
        """中文属性继承推理: X是Y, Y会Z => X会Z"""
        derived = []
        is_relations = {}  # {实例: 类别}
        can_relations = {}  # {类别: [属性]}

        for f in facts:
            # 匹配 "X是Y" 模式
            if '是' in f:
                parts = f.split('是')
                if len(parts) == 2:
                    inst = parts[0].strip()
                    cat = parts[1].strip()
                    if inst and cat:
                        is_relations[inst] = cat

            # 匹配 "X会Y" 或 "X能Y" 模式
            for verb in ['会', '能', '可以']:
                if verb in f:
                    parts = f.split(verb)
                    if len(parts) == 2:
                        subj = parts[0].strip()
                        prop = parts[1].strip()
                        if subj and prop:
                            if subj not in can_relations:
                                can_relations[subj] = []
                            can_relations[subj].append(prop)

        # 推导: 如果 X是Y 且 Y会Z，则 X会Z
        for inst, cat in is_relations.items():
            if cat in can_relations:
                for prop in can_relations[cat]:
                    conclusion = f"{inst}会{prop}"
                    derived.append({
                        "from": [f"{inst}是{cat}", f"{cat}会{prop}"],
                        "conclusion": conclusion,
                        "confidence": 0.85,
                        "rule": "chinese_property"
                    })

        return derived

    def derive_from_knowledge(self) -> List[Dict]:
        """从已有知识推导新知识"""
        facts = [content for _, content, _ in self.mind.memory.memories]

        all_derived = []
        for rule in self.deductive_rules:
            derived = rule["derive"](facts)
            all_derived.extend(derived)

        # 归纳推理
        induced = self._induce_rules(facts)
        all_derived.extend(induced)

        # 概念抽象
        abstracted = self.abstract_concepts(facts)
        all_derived.extend(abstracted)

        # 去重
        seen = set()
        unique = []
        for d in all_derived:
            if d["conclusion"] not in seen:
                seen.add(d["conclusion"])
                unique.append(d)
                self.derived_facts.append(d)

        return unique

    def _induce_rules(self, facts: List[str]) -> List[Dict]:
        """归纳推理: 从多个实例归纳一般规则"""
        derived = []
        # 收集 "X can Y" 模式
        can_do = {}  # {property: [instances]}

        for f in facts:
            m = re.search(r"(\w+?)s? can (\w+)", f.lower())
            if m:
                inst = m.group(1).rstrip('s')
                prop = m.group(2)
                if prop not in can_do:
                    can_do[prop] = []
                can_do[prop].append(inst)

        # 如果3个以上实例有相同属性，归纳规则
        for prop, instances in can_do.items():
            if len(instances) >= 3:
                conclusion = f"Many things can {prop}"
                derived.append({
                    "from": instances[:3],
                    "conclusion": conclusion,
                    "confidence": min(0.6 + len(instances) * 0.1, 0.9),
                    "rule": "induction"
                })

        return derived

    def abstract_concepts(self, facts: List[str]) -> List[Dict]:
        """概念抽象: 从具体实例中提取抽象概念"""
        derived = []
        # 收集 "X is Y" 关系
        is_a = {}  # {category: [instances]}

        for f in facts:
            m = re.search(r"(?:a |an )?(\w+) is (?:a |an )?(\w+)", f.lower())
            if m:
                inst, cat = m.group(1), m.group(2)
                if cat not in is_a:
                    is_a[cat] = []
                is_a[cat].append(inst)

        # 如果类别有多个实例，形成抽象概念
        for cat, instances in is_a.items():
            if len(instances) >= 2:
                conclusion = f"{cat.capitalize()} is a category with members: {', '.join(instances)}"
                derived.append({
                    "from": instances,
                    "conclusion": conclusion,
                    "confidence": 0.85,
                    "rule": "abstraction"
                })

        return derived

    def add_rule(self, pattern: str, conclusion: str, confidence: float = 0.9):
        """添加推理规则: IF pattern THEN conclusion"""
        self.inference_rules.append({
            "pattern": pattern,
            "conclusion": conclusion,
            "confidence": confidence
        })

    def infer(self, fact: str) -> List[Dict]:
        """从事实推导新知识"""
        results = []
        fact_vec = self.mind.semantic.encode_sentence(fact)

        for rule in self.inference_rules:
            pattern_vec = self.mind.semantic.encode_sentence(rule["pattern"])
            sim = self.mind.semantic.cosine_similarity(fact_vec, pattern_vec)

            if sim > 0.5:
                derived = {
                    "from": fact,
                    "rule": rule["pattern"],
                    "conclusion": rule["conclusion"],
                    "confidence": sim * rule["confidence"]
                }
                results.append(derived)
                self.derived_facts.append(derived)

        return results

    def multi_step_reason(self, start: str, max_steps: int = 3) -> List[str]:
        """多步推理链"""
        chain = [start]
        current = start

        for _ in range(max_steps):
            inferences = self.infer(current)
            if not inferences:
                break
            best = max(inferences, key=lambda x: x["confidence"])
            if best["conclusion"] in chain:
                break
            chain.append(best["conclusion"])
            current = best["conclusion"]

        return chain

    def chain_reasoning(self, query: str, max_depth: int = 3) -> Dict:
        """增强多步推理链 - 基于知识库自动构建推理路径"""
        result = {
            "query": query,
            "chain": [],
            "conclusion": None,
            "confidence": 0.0
        }

        # 获取所有知识
        facts = [content for _, content, _ in self.mind.memory.memories]
        if not facts:
            return result

        # 构建知识图：实体 -> 属性/关系
        knowledge_graph = self._build_knowledge_graph(facts)

        # 从查询中提取目标实体
        target_entity = self._extract_entity(query)
        if not target_entity:
            return result

        # 执行多步推理
        chain = self._trace_reasoning_path(target_entity, knowledge_graph, max_depth)
        result["chain"] = chain

        if chain:
            result["conclusion"] = chain[-1].get("conclusion", "")
            result["confidence"] = chain[-1].get("confidence", 0.5)

        return result

    def _build_knowledge_graph(self, facts: List[str]) -> Dict:
        """从知识构建图结构"""
        graph = {"is_a": {}, "can_do": {}, "has_prop": {}}

        for f in facts:
            # 解析中文 "X是Y" 关系
            if '是' in f:
                parts = f.split('是')
                if len(parts) == 2:
                    subj, obj = parts[0].strip(), parts[1].strip()
                    if subj and obj:
                        graph["is_a"][subj] = obj

            # 解析英文 "X is Y" 关系
            f_lower = f.lower()
            if ' is ' in f_lower:
                idx = f_lower.find(' is ')
                subj = f[:idx].strip()
                obj = f[idx+4:].strip()
                # 移除冠词
                for art in ['a ', 'an ', 'the ']:
                    if obj.lower().startswith(art):
                        obj = obj[len(art):]
                if subj and obj:
                    graph["is_a"][subj] = obj

            # 解析中文 "X会Y" 关系
            for verb in ['会', '能', '可以']:
                if verb in f:
                    parts = f.split(verb)
                    if len(parts) == 2:
                        subj, prop = parts[0].strip(), parts[1].strip()
                        if subj and prop:
                            if subj not in graph["can_do"]:
                                graph["can_do"][subj] = []
                            graph["can_do"][subj].append(prop)

            # 解析英文 "X can Y" 关系
            if ' can ' in f_lower:
                idx = f_lower.find(' can ')
                subj = f[:idx].strip()
                prop = f[idx+5:].strip()
                if subj and prop:
                    if subj not in graph["can_do"]:
                        graph["can_do"][subj] = []
                    graph["can_do"][subj].append(prop)

        return graph

    def _extract_entity(self, query: str) -> Optional[str]:
        """从查询中提取目标实体"""
        # 中文分隔词
        cn_splits = ['会', '能', '是', '可以', '像', '类似']
        # 英文分隔词
        en_splits = [' like ', ' similar to ', ' is ', ' can ', ' are ']
        # 停用词
        stop_words = ['什么', '吗', '？', '?', 'what', 'which', 'who']

        # 先尝试中文分隔
        for stop in cn_splits:
            if stop in query:
                parts = query.split(stop)
                entity = parts[0].strip()
                for prefix in ['为什么', '怎么', '如何']:
                    entity = entity.replace(prefix, '')
                if entity.strip():
                    return entity.strip()

        # 尝试英文分隔
        query_lower = query.lower()
        for stop in en_splits:
            if stop in query_lower:
                idx = query_lower.find(stop)
                entity = query[:idx].strip()
                for prefix in ['why ', 'how ', 'what ']:
                    if entity.lower().startswith(prefix):
                        entity = entity[len(prefix):]
                if entity.strip():
                    return entity.strip()

        # 回退：移除停用词
        entity = query
        for w in stop_words:
            entity = entity.replace(w, '')
        return entity.strip() if entity.strip() else None

    def _trace_reasoning_path(self, entity: str, graph: Dict, max_depth: int) -> List[Dict]:
        """追踪推理路径"""
        chain = []
        current = entity
        visited = {current}

        for depth in range(max_depth):
            step = self._single_step_reason(current, graph, visited)
            if not step:
                break
            chain.append(step)
            if step.get("next_entity"):
                current = step["next_entity"]
                visited.add(current)
            else:
                break

        return chain

    def _single_step_reason(self, entity: str, graph: Dict, visited: set) -> Optional[Dict]:
        """单步推理"""
        # 1. 优先检查 can_do 继承（通过 is_a 链）
        ancestor = entity
        path = [entity]
        while ancestor in graph["is_a"]:
            parent = graph["is_a"][ancestor]
            path.append(parent)
            if parent in graph["can_do"]:
                props = graph["can_do"][parent]
                if props:
                    # 置信度随推理链长度衰减
                    base_conf = 0.95
                    decay = 0.05 * (len(path) - 1)
                    confidence = max(0.5, base_conf - decay)
                    return {
                        "from": entity,
                        "relation": "inherit",
                        "to": props[0],
                        "path": path,
                        "conclusion": f"{entity}会{props[0]}",
                        "reasoning": f"{entity}是{path[1]}，{path[-1]}会{props[0]}，所以{entity}会{props[0]}",
                        "confidence": confidence,
                        "next_entity": None
                    }
            ancestor = parent

        # 2. 检查 is_a 关系
        if entity in graph["is_a"]:
            parent = graph["is_a"][entity]
            if parent not in visited:
                return {
                    "from": entity,
                    "relation": "is_a",
                    "to": parent,
                    "conclusion": f"{entity}是{parent}",
                    "confidence": 0.9,
                    "next_entity": parent
                }

        return None

    def backward_reasoning(self, query: str) -> Optional[Dict]:
        """反向推理 - 从结论追溯原因"""
        facts = [content for _, content, _ in self.mind.memory.memories]
        if not facts:
            return None

        graph = self._build_knowledge_graph(facts)
        entity = self._extract_entity(query)
        if not entity:
            return None

        # 查找实体的分类链
        chain = self._trace_category_chain(entity, graph)
        if not chain:
            return None

        return {
            "entity": entity,
            "chain": chain,
            "explanation": self._build_explanation(entity, chain, graph)
        }

    def _trace_category_chain(self, entity: str, graph: Dict) -> List[str]:
        """追踪实体的分类链"""
        chain = [entity]
        current = entity
        while current in graph["is_a"]:
            parent = graph["is_a"][current]
            chain.append(parent)
            current = parent
        return chain

    def _build_explanation(self, entity: str, chain: List[str], graph: Dict) -> str:
        """构建解释"""
        if len(chain) < 2:
            return f"{entity}的原因未知"

        # 找到属性来源
        for cat in chain[1:]:
            if cat in graph["can_do"]:
                props = graph["can_do"][cat]
                if props:
                    return f"因为{entity}是{chain[1]}，而{cat}会{props[0]}"

        return f"{entity}属于{' -> '.join(chain)}"

    def analogical_reasoning(self, query: str) -> Optional[Dict]:
        """类比推理 - A:B = C:D"""
        facts = [content for _, content, _ in self.mind.memory.memories]
        if not facts:
            return None

        graph = self._build_knowledge_graph(facts)
        entity = self._extract_entity(query)
        if not entity:
            return None

        # 找到实体的类别
        if entity not in graph["is_a"]:
            return None

        category = graph["is_a"][entity]

        # 找到同类别的其他实体
        siblings = [e for e, c in graph["is_a"].items() if c == category and e != entity]
        if not siblings:
            return None

        # 构建类比 - 根据语言选择格式
        is_chinese = any('\u4e00' <= c <= '\u9fff' for c in entity + category)
        if is_chinese:
            analogy = f"{entity}和{siblings[0]}都是{category}"
        else:
            analogy = f"{entity} and {siblings[0]} are both {category}"

        return {
            "entity": entity,
            "category": category,
            "siblings": siblings,
            "analogy": analogy
        }

    def hypothetical_reasoning(self, query: str) -> Optional[Dict]:
        """假设推理 - 如果...会怎样"""
        facts = [content for _, content, _ in self.mind.memory.memories]
        if not facts:
            return None

        # 提取假设条件和目标
        condition, target = self._parse_hypothesis(query)
        if not condition:
            return None

        graph = self._build_knowledge_graph(facts)

        # 基于假设条件推断结果
        consequences = self._infer_consequences(condition, target, graph)
        if not consequences:
            return None

        return {
            "condition": condition,
            "target": target,
            "consequences": consequences,
            "explanation": self._build_hypothesis_explanation(condition, consequences)
        }

    def _parse_hypothesis(self, query: str) -> Tuple[str, str]:
        """解析假设查询"""
        condition = ""
        target = ""

        # 中文模式: 如果X会怎样/会怎么样
        if '如果' in query:
            parts = query.split('如果')
            if len(parts) >= 2:
                rest = parts[1]
                # 移除问句词
                for stop in ['会怎样', '会怎么样', '怎么办', '会发生什么', '？', '?']:
                    rest = rest.replace(stop, '')
                condition = rest.strip()

        # 英文模式: if X, what happens / what if X
        elif 'if' in query.lower():
            parts = query.lower().split('if')
            if len(parts) >= 2:
                rest = parts[1]
                for stop in ['what happens', 'what would happen', '?']:
                    rest = rest.replace(stop, '')
                condition = rest.strip()

        return condition, target

    def _infer_consequences(self, condition: str, target: str, graph: Dict) -> List[Dict]:
        """推断假设条件的后果"""
        consequences = []

        # 解析"X是Y"形式的假设
        if '是' in condition:
            parts = condition.split('是')
            if len(parts) == 2:
                entity = parts[0].strip()
                hypo_category = parts[1].strip()
                # 基于假设的类别推断属性
                if hypo_category in graph["can_do"]:
                    for prop in graph["can_do"][hypo_category]:
                        consequences.append({
                            "type": "hypothetical_inherit",
                            "result": f"{entity}会{prop}",
                            "confidence": 0.85
                        })
                # 检查假设类别的父类
                if hypo_category in graph["is_a"]:
                    parent = graph["is_a"][hypo_category]
                    if parent in graph["can_do"]:
                        for prop in graph["can_do"][parent]:
                            consequences.append({
                                "type": "hypothetical_inherit",
                                "result": f"{entity}会{prop}",
                                "confidence": 0.8
                            })

        # 如果没有"是"形式，检查实体的现有属性
        if not consequences:
            for entity in graph["is_a"]:
                if entity in condition:
                    category = graph["is_a"][entity]
                    if category in graph["can_do"]:
                        for prop in graph["can_do"][category]:
                            consequences.append({
                                "type": "inherit",
                                "result": f"{entity}会{prop}",
                                "confidence": 0.8
                            })

        # 检查否定假设
        if '不是' in condition or '不会' in condition:
            for entity in graph["is_a"]:
                if entity in condition:
                    consequences.append({
                        "type": "negation",
                        "result": f"{entity}可能失去某些属性",
                        "confidence": 0.6
                    })

        return consequences

    def _build_hypothesis_explanation(self, condition: str, consequences: List[Dict]) -> str:
        """构建假设推理解释"""
        if not consequences:
            return f"无法推断'{condition}'的后果"

        results = [c["result"] for c in consequences[:2]]
        return f"如果{condition}，那么{'; '.join(results)}"

    def inductive_reasoning(self, query: str) -> Optional[Dict]:
        """归纳推理 - 发现共同点和规律"""
        facts = [content for _, content, _ in self.mind.memory.memories]
        if not facts:
            return None

        # 提取查询中的实体列表
        entities = self._extract_entities_from_query(query)
        if not entities:
            return None

        graph = self._build_knowledge_graph(facts)

        # 找到共同属性
        common = self._find_common_properties(entities, graph)
        if not common:
            return None

        return {
            "entities": entities,
            "common_category": common.get("category"),
            "common_properties": common.get("properties", []),
            "explanation": self._build_induction_explanation(entities, common)
        }

    def _extract_entities_from_query(self, query: str) -> List[str]:
        """从查询中提取实体列表"""
        entities = []

        # 移除问句词
        clean = query
        for stop in ['有什么共同点', '共同点是什么', '都是什么', '？', '?', '和', '与']:
            clean = clean.replace(stop, ' ')

        # 分割并清理
        parts = clean.split()
        for p in parts:
            p = p.strip()
            if p and len(p) > 0:
                entities.append(p)

        return entities

    def _find_common_properties(self, entities: List[str], graph: Dict) -> Dict:
        """找到实体的共同属性"""
        result = {"category": None, "properties": []}

        # 找共同类别
        categories = []
        for e in entities:
            if e in graph["is_a"]:
                categories.append(graph["is_a"][e])

        if categories:
            # 找最常见的类别
            from collections import Counter
            common_cat = Counter(categories).most_common(1)
            if common_cat and common_cat[0][1] >= 2:
                result["category"] = common_cat[0][0]

        # 找共同属性
        all_props = []
        for e in entities:
            if e in graph["can_do"]:
                all_props.extend(graph["can_do"][e])
            # 检查类别的属性
            if e in graph["is_a"]:
                cat = graph["is_a"][e]
                if cat in graph["can_do"]:
                    all_props.extend(graph["can_do"][cat])

        if all_props:
            from collections import Counter
            common_props = Counter(all_props).most_common(3)
            result["properties"] = [p[0] for p in common_props if p[1] >= 2]

        return result if result["category"] or result["properties"] else None

    def _build_induction_explanation(self, entities: List[str], common: Dict) -> str:
        """构建归纳推理解释"""
        parts = []
        names = '、'.join(entities[:3])

        if common.get("category"):
            parts.append(f"{names}都是{common['category']}")

        if common.get("properties"):
            props = '、'.join(common["properties"][:2])
            parts.append(f"它们都会{props}")

        return '；'.join(parts) if parts else f"未找到{names}的共同点"

    def detect_contradictions(self) -> List[Dict]:
        """检测知识库中的矛盾"""
        facts = [content for _, content, _ in self.mind.memory.memories]
        if not facts:
            return []

        contradictions = []
        graph = self._build_knowledge_graph(facts)

        # 1. 检测直接矛盾（X会Y vs X不会Y）
        direct = self._detect_direct_contradictions(facts)
        contradictions.extend(direct)

        # 2. 检测推理矛盾（X是Y, Y会Z, 但X不会Z）
        inferred = self._detect_inferred_contradictions(graph, facts)
        contradictions.extend(inferred)

        return contradictions

    def _detect_direct_contradictions(self, facts: List[str]) -> List[Dict]:
        """检测直接矛盾"""
        contradictions = []
        positive = {}  # {主体+属性: 事实}
        negative = {}  # {主体+属性: 事实}

        for f in facts:
            # 解析肯定形式
            for verb in ['会', '能', '可以']:
                if verb in f and '不' + verb not in f:
                    parts = f.split(verb)
                    if len(parts) == 2:
                        key = parts[0].strip() + '_' + parts[1].strip()
                        positive[key] = f

            # 解析否定形式
            for verb in ['不会', '不能', '不可以']:
                if verb in f:
                    parts = f.split(verb)
                    if len(parts) == 2:
                        key = parts[0].strip() + '_' + parts[1].strip()
                        negative[key] = f

        # 找交集
        for key in positive:
            if key in negative:
                contradictions.append({
                    "type": "direct",
                    "fact1": positive[key],
                    "fact2": negative[key],
                    "explanation": f"矛盾：'{positive[key]}' 与 '{negative[key]}'"
                })

        return contradictions

    def _detect_inferred_contradictions(self, graph: Dict, facts: List[str]) -> List[Dict]:
        """检测推理矛盾"""
        contradictions = []

        # 收集否定事实
        negatives = {}
        for f in facts:
            for verb in ['不会', '不能']:
                if verb in f:
                    parts = f.split(verb)
                    if len(parts) == 2:
                        subj = parts[0].strip()
                        prop = parts[1].strip()
                        negatives[subj + '_' + prop] = f

        # 检查推理结果是否与否定事实矛盾
        for entity in graph["is_a"]:
            cat = graph["is_a"][entity]
            if cat in graph["can_do"]:
                for prop in graph["can_do"][cat]:
                    key = entity + '_' + prop
                    if key in negatives:
                        contradictions.append({
                            "type": "inferred",
                            "inferred": f"{entity}会{prop}（从{entity}是{cat}推理）",
                            "fact": negatives[key],
                            "explanation": f"推理矛盾：推理得{entity}会{prop}，但记忆中{negatives[key]}"
                        })

        return contradictions

    def generate_questions(self) -> List[Dict]:
        """自主提问 - 发现知识空白"""
        facts = [content for _, content, _ in self.mind.memory.memories]
        if not facts:
            return []

        questions = []
        graph = self._build_knowledge_graph(facts)

        # 1. 对未知属性提问
        prop_questions = self._question_unknown_properties(graph)
        questions.extend(prop_questions)

        # 2. 对未知类别提问
        cat_questions = self._question_unknown_categories(graph)
        questions.extend(cat_questions)

        # 3. 对矛盾提问
        contradiction_questions = self._question_contradictions()
        questions.extend(contradiction_questions)

        return questions

    def _question_unknown_properties(self, graph: Dict) -> List[Dict]:
        """对未知属性提问"""
        questions = []

        # 找到有类别但没有属性的实体
        for entity in graph["is_a"]:
            cat = graph["is_a"][entity]
            # 检查实体是否有直接属性
            has_props = entity in graph["can_do"]
            # 检查类别是否有属性
            cat_has_props = cat in graph["can_do"]

            if not has_props and not cat_has_props:
                questions.append({
                    "type": "property",
                    "entity": entity,
                    "question": f"{entity}有什么能力？",
                    "reason": f"知道{entity}是{cat}，但不知道它能做什么"
                })

        return questions[:3]  # 限制数量

    def _question_unknown_categories(self, graph: Dict) -> List[Dict]:
        """对未知类别提问"""
        questions = []

        # 找到有属性但没有类别的实体
        for entity in graph["can_do"]:
            if entity not in graph["is_a"]:
                questions.append({
                    "type": "category",
                    "entity": entity,
                    "question": f"{entity}是什么？",
                    "reason": f"知道{entity}的能力，但不知道它属于什么类别"
                })

        return questions[:3]

    def _question_contradictions(self) -> List[Dict]:
        """对矛盾提问"""
        questions = []
        contradictions = self.detect_contradictions()

        for c in contradictions[:2]:
            if c["type"] == "inferred":
                questions.append({
                    "type": "clarification",
                    "question": f"为什么{c['fact']}？",
                    "reason": c["explanation"]
                })

        return questions

    def generalize_knowledge(self) -> List[Dict]:
        """知识泛化 - 从实例抽象规则"""
        facts = [content for _, content, _ in self.mind.memory.memories]
        if not facts:
            return []

        generalizations = []
        graph = self._build_knowledge_graph(facts)

        # 1. 从多个实例泛化属性规则
        prop_rules = self._generalize_properties(graph)
        generalizations.extend(prop_rules)

        # 2. 从多个实例泛化类别规则
        cat_rules = self._generalize_categories(graph)
        generalizations.extend(cat_rules)

        return generalizations

    def _generalize_properties(self, graph: Dict) -> List[Dict]:
        """泛化属性规则"""
        rules = []
        from collections import defaultdict

        # 收集每个类别下实例的属性
        cat_props = defaultdict(list)
        for entity in graph["is_a"]:
            cat = graph["is_a"][entity]
            if entity in graph["can_do"]:
                for prop in graph["can_do"][entity]:
                    cat_props[cat].append(prop)

        # 如果同类别多个实例有相同属性，泛化为规则
        for cat, props in cat_props.items():
            from collections import Counter
            common = Counter(props).most_common(3)
            for prop, count in common:
                if count >= 2:
                    rules.append({
                        "type": "property_rule",
                        "rule": f"{cat}会{prop}",
                        "confidence": min(0.6 + count * 0.1, 0.9),
                        "evidence_count": count
                    })

        return rules

    def _generalize_categories(self, graph: Dict) -> List[Dict]:
        """泛化类别规则"""
        rules = []
        from collections import defaultdict

        # 收集每个类别的实例数
        cat_count = defaultdict(int)
        for entity, cat in graph["is_a"].items():
            cat_count[cat] += 1

        # 如果类别有多个实例，生成泛化规则
        for cat, count in cat_count.items():
            if count >= 3:
                rules.append({
                    "type": "category_rule",
                    "rule": f"{cat}是一个常见类别",
                    "confidence": min(0.5 + count * 0.1, 0.9),
                    "instance_count": count
                })

        return rules

    def recursive_derive(self, depth: int = 2) -> List[Dict]:
        """递归推导：将推导结果作为新输入继续推导"""
        all_derived = []
        for d in range(depth):
            new = self.derive_from_knowledge()
            if not new:
                break
            all_derived.extend(new)
            # 将新知识加入记忆供下轮推导
            for item in new:
                if item["confidence"] > 0.7:
                    self.mind.learn(item["conclusion"], item["confidence"])
        return all_derived

    def transfer_knowledge(self, source_domain: str, target_domain: str) -> List[Dict]:
        """学习迁移: 将一个领域的知识应用到另一个领域"""
        derived = []
        facts = [c for _, c, _ in self.mind.memory.memories]

        # 找到源领域的知识模式
        source_facts = [f for f in facts if source_domain.lower() in f.lower()]

        for sf in source_facts:
            # 提取模式并迁移
            pattern = sf.lower().replace(source_domain.lower(), "{X}")
            transferred = pattern.replace("{X}", target_domain)

            derived.append({
                "from": sf,
                "conclusion": transferred.capitalize(),
                "confidence": 0.6,
                "rule": "transfer"
            })

        return derived

    def counterfactual_reason(self, condition: str, negated: bool = True) -> List[Dict]:
        """反事实推理: 如果X不成立/成立，会怎样"""
        results = []

        # 找到与条件相关的因果链
        for cause, effect, strength in self.mind.causal.causal_links:
            if condition.lower() in cause.lower():
                if negated:
                    conclusion = f"Without {cause}, {effect} would not occur"
                else:
                    conclusion = f"With {cause}, {effect} would occur"
                results.append({
                    "condition": condition,
                    "conclusion": conclusion,
                    "confidence": strength * 0.8,
                    "rule": "counterfactual"
                })

        return results


class KnowledgeValidator:
    """知识验证器 - 检测矛盾和错误"""

    def __init__(self, mind):
        self.mind = mind
        self.contradictions = []
        self.opposites = {
            "true": "false", "false": "true",
            "hot": "cold", "cold": "hot",
            "big": "small", "small": "big",
            "up": "down", "down": "up",
            "yes": "no", "no": "yes",
            "can": "cannot", "cannot": "can"
        }

    def check_contradiction(self, new_fact: str) -> Optional[Dict]:
        """检查新知识是否与已有知识矛盾"""
        new_lower = new_fact.lower()

        for vec, content, imp in self.mind.memory.memories:
            content_lower = content.lower()

            # 检查直接否定
            if self._is_negation(new_lower, content_lower):
                contradiction = {
                    "new": new_fact,
                    "existing": content,
                    "type": "negation"
                }
                self.contradictions.append(contradiction)
                return contradiction

            # 检查反义词冲突
            conflict = self._check_opposite_conflict(new_lower, content_lower)
            if conflict:
                contradiction = {
                    "new": new_fact,
                    "existing": content,
                    "type": "opposite",
                    "detail": conflict
                }
                self.contradictions.append(contradiction)
                return contradiction

        return None

    def _is_negation(self, s1: str, s2: str) -> bool:
        """检查是否为否定关系"""
        words1 = set(s1.split())
        words2 = set(s2.split())

        # 一个有 not/never，另一个没有
        neg_words = {"not", "never", "no", "cannot"}
        has_neg1 = bool(words1 & neg_words)
        has_neg2 = bool(words2 & neg_words)

        if has_neg1 != has_neg2:
            # 去掉否定词后比较
            clean1 = words1 - neg_words
            clean2 = words2 - neg_words
            overlap = len(clean1 & clean2)
            if overlap >= 2:
                return True
        return False

    def _check_opposite_conflict(self, s1: str, s2: str) -> Optional[str]:
        """检查反义词冲突"""
        words1 = s1.split()
        words2 = s2.split()

        for w1 in words1:
            if w1 in self.opposites:
                opp = self.opposites[w1]
                if opp in words2:
                    # 检查主语是否相同
                    common = set(words1) & set(words2)
                    if len(common) >= 2:
                        return f"{w1} vs {opp}"
        return None

    def validate_learning(self, fact: str) -> Tuple[bool, Optional[Dict]]:
        """验证是否可以学习该知识"""
        contradiction = self.check_contradiction(fact)
        if contradiction:
            return False, contradiction
        return True, None


class CuriosityEngine:
    """好奇心引擎 - 发现知识空白并自主提问"""

    def __init__(self, mind):
        self.mind = mind
        self.questions_asked = []
        self.knowledge_gaps = []

    def find_gaps(self) -> List[str]:
        """发现知识空白"""
        gaps = []

        # 检查因果链的断点
        for cause, effect, _ in self.mind.causal.causal_links:
            # 检查是否知道为什么
            why_q = f"why does {cause} cause {effect}"
            memories = self.mind.memory.recall(why_q, top_k=1)
            if not memories or memories[0][1] < 0.5:
                gaps.append(f"Why does {cause} lead to {effect}?")

        # 检查知识图谱的孤立节点
        connected = set()
        for s, r, o in self.mind.kg.relations:
            connected.add(s)
            connected.add(o)

        for entity in self.mind.kg.entities:
            if entity not in connected:
                gaps.append(f"What is {entity} related to?")

        self.knowledge_gaps = gaps
        return gaps[:5]

    def generate_questions(self, topic: str, n: int = 3) -> List[str]:
        """针对主题生成探索性问题"""
        templates = [
            f"What is {topic}?",
            f"Why is {topic} important?",
            f"How does {topic} work?",
            f"What causes {topic}?",
            f"What is the opposite of {topic}?"
        ]

        questions = []
        for q in templates[:n]:
            memories = self.mind.memory.recall(q, top_k=1)
            # 如果没有高度相关的记忆，说明这是知识空白
            if not memories or memories[0][1] < 0.9:
                questions.append(q)
                self.questions_asked.append(q)

        return questions

    def generate_learning_goals(self) -> List[Dict]:
        """生成学习目标并排序"""
        goals = []

        # 从知识空白生成目标
        gaps = self.find_gaps()
        for g in gaps:
            goals.append({
                "goal": g,
                "priority": 0.8,
                "type": "gap"
            })

        # 从未完成的因果链生成目标
        for cause, effect, strength in self.mind.causal.causal_links:
            if strength < 0.7:
                goals.append({
                    "goal": f"Strengthen understanding of {cause}->{effect}",
                    "priority": 0.6,
                    "type": "strengthen"
                })

        # 按优先级排序
        goals.sort(key=lambda x: -x["priority"])
        return goals[:5]

    def explore_unknown(self) -> Optional[str]:
        """探索未知领域，返回最值得探索的问题"""
        gaps = self.find_gaps()
        if gaps:
            return gaps[0]

        # 找新颖度最高的已知概念
        best_novelty = 0
        best_topic = None

        for word in list(self.mind.semantic.word_vectors.keys())[:50]:
            novelty = self.mind.curiosity.novelty_score(word)
            if novelty > best_novelty:
                best_novelty = novelty
                best_topic = word

        if best_topic:
            questions = self.generate_questions(best_topic, 1)
            if questions:
                return questions[0]

        return None


class NumericReasoner:
    """数值推理 - 基本数学计算和比较"""

    def __init__(self):
        self.number_words = {
            "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4,
            "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
            "ten": 10, "eleven": 11, "twelve": 12
        }

    def extract_numbers(self, text: str) -> List[float]:
        """从文本提取数字"""
        nums = []
        for m in re.finditer(r'-?\d+\.?\d*', text):
            nums.append(float(m.group()))
        for word, val in self.number_words.items():
            if word in text.lower():
                nums.append(val)
        return nums

    def calculate(self, expr: str) -> Optional[float]:
        """计算简单表达式"""
        nums = self.extract_numbers(expr)
        lower = expr.lower()
        # 平方运算（只需要一个数）
        if "平方" in lower or "squared" in lower or "square" in lower:
            if nums:
                return nums[0] ** 2
        # 次方运算
        if "次方" in lower or "次幂" in lower or "power" in lower:
            if len(nums) >= 2:
                return nums[0] ** nums[1]
        if len(nums) < 2:
            return None
        if "plus" in lower or "+" in expr or "加" in lower:
            return nums[0] + nums[1]
        if "minus" in lower or "-" in expr or "减" in lower:
            return nums[0] - nums[1]
        if "times" in lower or "*" in expr or "乘" in lower:
            return nums[0] * nums[1]
        if "divided" in lower or "/" in expr or "除" in lower:
            return nums[0] / nums[1] if nums[1] != 0 else None
        return None

    def compare(self, a: float, b: float) -> str:
        """比较两个数"""
        if a > b:
            return "greater"
        elif a < b:
            return "less"
        return "equal"


class TemporalReasoner:
    """时序推理 - 理解事件时间顺序"""

    def __init__(self):
        self.events: List[Tuple[str, int]] = []  # (event, order)
        self.before_after = {
            "before": -1, "after": 1, "then": 1,
            "first": -1, "later": 1, "finally": 2
        }

    def add_event(self, event: str, order: int):
        """添加事件"""
        self.events.append((event, order))
        self.events.sort(key=lambda x: x[1])

    def get_sequence(self) -> List[str]:
        """获取事件序列"""
        return [e for e, _ in self.events]

    def happens_before(self, e1: str, e2: str) -> Optional[bool]:
        """判断e1是否在e2之前"""
        o1 = o2 = None
        for e, o in self.events:
            if e1.lower() in e.lower():
                o1 = o
            if e2.lower() in e.lower():
                o2 = o
        if o1 is not None and o2 is not None:
            return o1 < o2
        return None


class SpatialReasoner:
    """空间推理 - 理解空间关系"""

    def __init__(self):
        self.positions: Dict[str, Tuple[int, int, int]] = {}
        self.relations = {
            "above": (0, 0, 1), "below": (0, 0, -1),
            "left": (-1, 0, 0), "right": (1, 0, 0),
            "front": (0, 1, 0), "behind": (0, -1, 0)
        }

    def set_position(self, obj: str, x: int, y: int, z: int):
        """设置对象位置"""
        self.positions[obj.lower()] = (x, y, z)

    def get_relation(self, obj1: str, obj2: str) -> Optional[str]:
        """获取两个对象的空间关系"""
        p1 = self.positions.get(obj1.lower())
        p2 = self.positions.get(obj2.lower())
        if not p1 or not p2:
            return None
        dx, dy, dz = p1[0]-p2[0], p1[1]-p2[1], p1[2]-p2[2]
        if dz > 0:
            return "above"
        if dz < 0:
            return "below"
        if dx < 0:
            return "left of"
        if dx > 0:
            return "right of"
        return "same position"


class ProbabilisticReasoner:
    """概率推理 - 处理不确定性"""

    def __init__(self):
        self.priors: Dict[str, float] = {}
        self.conditionals: Dict[Tuple[str, str], float] = {}

    def set_prior(self, event: str, prob: float):
        """设置先验概率"""
        self.priors[event.lower()] = max(0, min(1, prob))

    def set_conditional(self, event: str, given: str, prob: float):
        """设置条件概率 P(event|given)"""
        self.conditionals[(event.lower(), given.lower())] = prob

    def get_probability(self, event: str) -> float:
        """获取事件概率"""
        return self.priors.get(event.lower(), 0.5)

    def bayes_update(self, hyp: str, evidence: str) -> float:
        """贝叶斯更新: P(H|E)"""
        p_h = self.priors.get(hyp.lower(), 0.5)
        p_e_h = self.conditionals.get((evidence.lower(), hyp.lower()), 0.5)
        p_e = self.priors.get(evidence.lower(), 0.5)
        if p_e == 0:
            return p_h
        return (p_e_h * p_h) / p_e


class CommonsenseReasoner:
    """常识推理 - 应用日常知识"""

    def __init__(self):
        self.facts = {
            "water": ["is liquid", "is wet", "flows downward"],
            "fire": ["is hot", "produces light", "needs oxygen"],
            "ice": ["is cold", "is solid", "melts when heated"],
            "sun": ["is bright", "rises in east", "sets in west"],
        }
        self.implications = {
            "rain": "things get wet",
            "night": "it is dark",
            "winter": "it is cold",
        }

    def get_properties(self, obj: str) -> List[str]:
        """获取对象的常识属性"""
        return self.facts.get(obj.lower(), [])

    def infer(self, situation: str) -> Optional[str]:
        """从情境推断结果"""
        for trigger, result in self.implications.items():
            if trigger in situation.lower():
                return result
        return None


class MetaReasoner:
    """元推理 - 推理自己的推理过程"""

    def __init__(self):
        self.reasoning_trace: List[Dict] = []

    def log_step(self, step_type: str, input_data: str, output: str, conf: float):
        """记录推理步骤"""
        self.reasoning_trace.append({
            "type": step_type,
            "input": input_data,
            "output": output,
            "confidence": conf
        })

    def analyze_trace(self) -> Dict:
        """分析推理轨迹"""
        if not self.reasoning_trace:
            return {"quality": 0, "issues": []}
        avg_conf = sum(s["confidence"] for s in self.reasoning_trace) / len(self.reasoning_trace)
        weak = [s for s in self.reasoning_trace if s["confidence"] < 0.5]
        return {
            "quality": avg_conf,
            "steps": len(self.reasoning_trace),
            "weak_steps": len(weak)
        }

    def suggest_improvement(self) -> Optional[str]:
        """建议改进"""
        analysis = self.analyze_trace()
        if analysis["weak_steps"] > 0:
            return "Review weak reasoning steps"
        if analysis["quality"] < 0.6:
            return "Gather more evidence"
        return None


class CompositeReasoner:
    """组合推理 - 整合多种推理方式"""

    def __init__(self, mind):
        self.mind = mind

    def reason(self, query: str) -> Dict:
        """组合多种推理解决问题"""
        results = {"query": query, "methods": [], "answer": None}

        # 1. 记忆检索
        mem = self.mind.memory.recall(query, top_k=1)
        if mem and mem[0][1] > 0.6:
            results["methods"].append(("memory", mem[0][0], mem[0][1]))

        # 2. 因果推理
        words = query.lower().split()
        for w in words[:3]:
            chain = self.mind.causal.causal_chain(w, 2)
            if len(chain) > 1:
                results["methods"].append(("causal", " -> ".join(chain), 0.8))
                break

        # 选择最佳答案
        if results["methods"]:
            best = max(results["methods"], key=lambda x: x[2])
            results["answer"] = best[1]

        return results


class MetaLearner:
    """元学习 - 学习如何学习"""

    def __init__(self):
        self.strategies: Dict[str, float] = {
            "memorize": 0.5,
            "reason": 0.5,
            "analogize": 0.5
        }
        self.history: List[Dict] = []

    def record_attempt(self, strategy: str, success: bool):
        """记录学习尝试"""
        self.history.append({"strategy": strategy, "success": success})
        if strategy in self.strategies:
            delta = 0.1 if success else -0.05
            self.strategies[strategy] = max(0.1, min(1.0, self.strategies[strategy] + delta))

    def best_strategy(self) -> str:
        """选择最佳学习策略"""
        return max(self.strategies, key=self.strategies.get)


class InductiveReasoner:
    """归纳推理 - 从实例归纳规律"""

    def __init__(self):
        self.examples: List[Dict] = []

    def add_example(self, inputs: Dict, output: str):
        """添加实例"""
        self.examples.append({"inputs": inputs, "output": output})

    def induce_rule(self) -> Optional[str]:
        """归纳规则"""
        if len(self.examples) < 2:
            return None
        outputs = [e["output"] for e in self.examples]
        if len(set(outputs)) == 1:
            return f"Always: {outputs[0]}"
        return None


class AbductiveReasoner:
    """溯因推理 - 从结果推断原因"""

    def __init__(self):
        self.observations: List[str] = []
        self.hypotheses: List[Tuple[str, float]] = []

    def observe(self, fact: str):
        """观察事实"""
        self.observations.append(fact)

    def abduce(self, effect: str, possible_causes: List[str]) -> str:
        """推断最可能的原因"""
        if not possible_causes:
            return "Unknown cause"
        return f"Best explanation: {possible_causes[0]}"


class DefaultReasoner:
    """默认推理 - 处理不完整信息"""

    def __init__(self):
        self.defaults: Dict[str, str] = {}

    def set_default(self, category: str, value: str):
        """设置默认值"""
        self.defaults[category.lower()] = value

    def assume(self, category: str) -> Optional[str]:
        """获取默认假设"""
        return self.defaults.get(category.lower())


class ModalReasoner:
    """模态推理 - 处理可能性和必然性"""

    def __init__(self):
        self.necessary: Set[str] = set()
        self.possible: Set[str] = set()

    def add_necessary(self, fact: str):
        """添加必然事实"""
        self.necessary.add(fact.lower())
        self.possible.add(fact.lower())

    def add_possible(self, fact: str):
        """添加可能事实"""
        self.possible.add(fact.lower())

    def is_necessary(self, fact: str) -> bool:
        """判断是否必然"""
        return fact.lower() in self.necessary

    def is_possible(self, fact: str) -> bool:
        """判断是否可能"""
        return fact.lower() in self.possible


class BeliefRevision:
    """信念修正 - 根据新证据更新信念"""

    def __init__(self):
        self.beliefs: Dict[str, float] = {}

    def believe(self, fact: str, conf: float):
        """添加信念"""
        self.beliefs[fact.lower()] = conf

    def revise(self, fact: str, evidence: float):
        """修正信念"""
        key = fact.lower()
        if key in self.beliefs:
            old = self.beliefs[key]
            self.beliefs[key] = old * 0.6 + evidence * 0.4
        else:
            self.beliefs[key] = evidence


class ArgumentReasoner:
    """论证推理 - 构建和评估论证"""

    def __init__(self):
        self.arguments: List[Dict] = []

    def add_argument(self, premises: List[str], conclusion: str):
        """添加论证"""
        self.arguments.append({
            "premises": premises,
            "conclusion": conclusion,
            "strength": len(premises) * 0.2
        })

    def evaluate(self, conclusion: str) -> float:
        """评估结论的支持度"""
        support = 0.0
        for arg in self.arguments:
            if arg["conclusion"].lower() == conclusion.lower():
                support += arg["strength"]
        return min(1.0, support)


class ConstraintSolver:
    """约束满足推理 - 在约束条件下寻找解"""

    def __init__(self):
        self.variables: Dict[str, List] = {}  # 变量及其可能值
        self.constraints: List[callable] = []

    def add_variable(self, name: str, domain: List):
        """添加变量及其取值范围"""
        self.variables[name] = domain

    def add_constraint(self, constraint: callable):
        """添加约束函数"""
        self.constraints.append(constraint)

    def solve(self) -> Optional[Dict]:
        """回溯搜索求解"""
        return self._backtrack({})

    def _backtrack(self, assignment: Dict) -> Optional[Dict]:
        if len(assignment) == len(self.variables):
            return assignment
        var = self._select_unassigned(assignment)
        for value in self.variables[var]:
            assignment[var] = value
            if self._is_consistent(assignment):
                result = self._backtrack(assignment)
                if result:
                    return result
            del assignment[var]
        return None

    def _select_unassigned(self, assignment: Dict) -> str:
        for var in self.variables:
            if var not in assignment:
                return var
        return None

    def _is_consistent(self, assignment: Dict) -> bool:
        for constraint in self.constraints:
            try:
                if not constraint(assignment):
                    return False
            except KeyError:
                pass
        return True


class AnalogicalTransfer:
    """类比迁移 - 将一个领域的结构映射到另一个领域"""

    def __init__(self):
        self.mappings: List[Dict] = []

    def create_mapping(self, source: Dict, target: Dict) -> Dict:
        """创建结构映射"""
        mapping = {"source": source, "target": target, "correspondences": {}}
        for s_key in source:
            if s_key in target:
                mapping["correspondences"][s_key] = s_key
        self.mappings.append(mapping)
        return mapping

    def transfer(self, source_knowledge: str, mapping: Dict) -> str:
        """迁移知识"""
        result = source_knowledge
        for s, t in mapping.get("correspondences", {}).items():
            result = result.replace(s, t)
        return result

    def find_similar_structure(self, query: Dict) -> Optional[Dict]:
        """找到结构相似的映射"""
        best_match = None
        best_score = 0
        for m in self.mappings:
            score = len(set(query.keys()) & set(m["source"].keys()))
            if score > best_score:
                best_score = score
                best_match = m
        return best_match


class CaseBasedReasoner:
    """案例推理 - 基于过去案例解决新问题"""

    def __init__(self):
        self.cases: List[Dict] = []

    def add_case(self, problem: str, solution: str, outcome: str):
        """添加案例"""
        self.cases.append({
            "problem": problem.lower(),
            "solution": solution,
            "outcome": outcome,
            "success": outcome.lower() in ["success", "good", "positive"]
        })

    def retrieve(self, problem: str, top_k: int = 3) -> List[Dict]:
        """检索相似案例"""
        problem_words = set(problem.lower().split())
        scored = []
        for case in self.cases:
            case_words = set(case["problem"].split())
            overlap = len(problem_words & case_words)
            scored.append((case, overlap))
        scored.sort(key=lambda x: -x[1])
        return [c for c, _ in scored[:top_k]]

    def adapt(self, case: Dict, new_problem: str) -> str:
        """调整案例解决方案"""
        return f"Based on similar case: {case['solution']}"

    def solve(self, problem: str) -> Optional[str]:
        """解决新问题"""
        similar = self.retrieve(problem, 1)
        if similar and similar[0]["success"]:
            return self.adapt(similar[0], problem)
        return None


class ScenarioReasoner:
    """场景推理 - 模拟不同场景的结果"""

    def __init__(self):
        self.scenarios: List[Dict] = []

    def create_scenario(self, name: str, conditions: Dict) -> Dict:
        """创建场景"""
        scenario = {"name": name, "conditions": conditions, "outcomes": []}
        self.scenarios.append(scenario)
        return scenario

    def simulate(self, scenario: Dict, action: str) -> str:
        """模拟场景中的行动结果"""
        conditions = scenario.get("conditions", {})
        if "danger" in conditions and conditions["danger"]:
            return f"Action '{action}' is risky in this scenario"
        return f"Action '{action}' likely succeeds"

    def compare_scenarios(self) -> List[str]:
        """比较所有场景"""
        return [s["name"] for s in self.scenarios]


class FuzzyReasoner:
    """模糊推理 - 处理不精确的概念"""

    def __init__(self):
        self.fuzzy_sets: Dict[str, Dict] = {}

    def define_fuzzy_set(self, name: str, low: float, mid: float, high: float):
        """定义模糊集合"""
        self.fuzzy_sets[name] = {"low": low, "mid": mid, "high": high}

    def membership(self, value: float, set_name: str) -> float:
        """计算隶属度"""
        if set_name not in self.fuzzy_sets:
            return 0.0
        fs = self.fuzzy_sets[set_name]
        if value <= fs["low"] or value >= fs["high"]:
            return 0.0
        if value == fs["mid"]:
            return 1.0
        if value < fs["mid"]:
            return (value - fs["low"]) / (fs["mid"] - fs["low"])
        return (fs["high"] - value) / (fs["high"] - fs["mid"])

    def fuzzy_and(self, a: float, b: float) -> float:
        return min(a, b)

    def fuzzy_or(self, a: float, b: float) -> float:
        return max(a, b)


class HierarchicalReasoner:
    """层次推理 - 多层次抽象推理"""

    def __init__(self):
        self.hierarchy: Dict[str, List[str]] = {}

    def add_level(self, parent: str, children: List[str]):
        """添加层次关系"""
        self.hierarchy[parent.lower()] = [c.lower() for c in children]

    def get_ancestors(self, item: str) -> List[str]:
        """获取所有祖先"""
        ancestors = []
        for parent, children in self.hierarchy.items():
            if item.lower() in children:
                ancestors.append(parent)
                ancestors.extend(self.get_ancestors(parent))
        return ancestors

    def get_descendants(self, item: str) -> List[str]:
        """获取所有后代"""
        descendants = []
        children = self.hierarchy.get(item.lower(), [])
        for child in children:
            descendants.append(child)
            descendants.extend(self.get_descendants(child))
        return descendants


class GraphReasoner:
    """图推理 - 基于图结构的推理"""

    def __init__(self):
        self.nodes: Set[str] = set()
        self.edges: List[Tuple[str, str, str]] = []

    def add_node(self, node: str):
        self.nodes.add(node.lower())

    def add_edge(self, src: str, rel: str, dst: str):
        self.edges.append((src.lower(), rel.lower(), dst.lower()))

    def find_path(self, start: str, end: str) -> List[str]:
        """BFS找路径"""
        from collections import deque
        visited = {start.lower()}
        queue = deque([(start.lower(), [start.lower()])])
        while queue:
            node, path = queue.popleft()
            if node == end.lower():
                return path
            for s, r, d in self.edges:
                if s == node and d not in visited:
                    visited.add(d)
                    queue.append((d, path + [d]))
        return []

    def get_neighbors(self, node: str) -> List[str]:
        return [d for s, r, d in self.edges if s == node.lower()]


class PlanningReasoner:
    """规划推理 - 目标导向的行动规划"""

    def __init__(self):
        self.actions: List[Dict] = []
        self.state: Dict[str, bool] = {}

    def add_action(self, name: str, precond: Dict, effect: Dict):
        """添加行动"""
        self.actions.append({
            "name": name,
            "preconditions": precond,
            "effects": effect
        })

    def set_state(self, key: str, value: bool):
        self.state[key] = value

    def applicable(self, action: Dict) -> bool:
        """检查行动是否可执行"""
        for k, v in action["preconditions"].items():
            if self.state.get(k) != v:
                return False
        return True

    def apply(self, action: Dict):
        """执行行动"""
        for k, v in action["effects"].items():
            self.state[k] = v

    def plan(self, goal: Dict) -> List[str]:
        """简单前向规划"""
        plan = []
        for _ in range(10):
            if all(self.state.get(k) == v for k, v in goal.items()):
                return plan
            for action in self.actions:
                if self.applicable(action):
                    self.apply(action)
                    plan.append(action["name"])
                    break
        return plan


class ExplanationEngine:
    """解释引擎 - 生成推理解释"""

    def __init__(self):
        self.explanations: List[Dict] = []

    def explain(self, conclusion: str, premises: List[str]) -> str:
        """生成解释"""
        exp = {
            "conclusion": conclusion,
            "premises": premises,
            "explanation": f"Because {', '.join(premises)}, therefore {conclusion}"
        }
        self.explanations.append(exp)
        return exp["explanation"]

    def why(self, fact: str) -> Optional[str]:
        """回答为什么"""
        for exp in self.explanations:
            if exp["conclusion"].lower() == fact.lower():
                return exp["explanation"]
        return None


class UncertaintyReasoner:
    """不确定性推理 - 处理不完整信息"""

    def __init__(self):
        self.certainties: Dict[str, float] = {}

    def set_certainty(self, fact: str, cert: float):
        self.certainties[fact.lower()] = max(0, min(1, cert))

    def get_certainty(self, fact: str) -> float:
        return self.certainties.get(fact.lower(), 0.5)

    def combine(self, facts: List[str]) -> float:
        """组合多个事实的确定性"""
        if not facts:
            return 0.5
        certs = [self.get_certainty(f) for f in facts]
        return sum(certs) / len(certs)


class ContextReasoner:
    """上下文推理 - 基于上下文的推理"""

    def __init__(self):
        self.context: Dict[str, str] = {}

    def set_context(self, key: str, value: str):
        self.context[key.lower()] = value

    def get_context(self, key: str) -> Optional[str]:
        return self.context.get(key.lower())

    def reason_with_context(self, query: str) -> str:
        """基于上下文推理"""
        for k, v in self.context.items():
            if k in query.lower():
                return f"In context of {k}: {v}"
        return "No relevant context found"


class MultiStepPlanner:
    """多步规划器 - 复杂任务分解"""

    def __init__(self):
        self.steps: List[Dict] = []

    def decompose(self, goal: str) -> List[str]:
        """分解目标为子步骤"""
        words = goal.split()
        if len(words) <= 3:
            return [goal]
        mid = len(words) // 2
        return [" ".join(words[:mid]), " ".join(words[mid:])]

    def add_step(self, step: str, deps: List[int] = None):
        """添加步骤"""
        self.steps.append({"step": step, "deps": deps or [], "done": False})

    def next_step(self) -> Optional[str]:
        """获取下一个可执行步骤"""
        for i, s in enumerate(self.steps):
            if not s["done"]:
                if all(self.steps[d]["done"] for d in s["deps"]):
                    return s["step"]
        return None

    def complete_step(self, step: str):
        """标记步骤完成"""
        for s in self.steps:
            if s["step"] == step:
                s["done"] = True


class PatternMatcher:
    """模式匹配器 - 识别和匹配模式"""

    def __init__(self):
        self.patterns: List[Dict] = []

    def add_pattern(self, name: str, template: str):
        """添加模式"""
        self.patterns.append({"name": name, "template": template})

    def match(self, text: str) -> Optional[str]:
        """匹配模式"""
        for p in self.patterns:
            if self._matches(text, p["template"]):
                return p["name"]
        return None

    def _matches(self, text: str, template: str) -> bool:
        """简单模板匹配"""
        t_words = template.lower().split()
        text_words = text.lower().split()
        return all(w in text_words for w in t_words if w != "*")


class SemanticMatcher:
    """语义匹配器 - 基于语义的匹配"""

    def __init__(self):
        self.synonyms: Dict[str, List[str]] = {
            "big": ["large", "huge", "giant"],
            "small": ["tiny", "little", "mini"],
            "fast": ["quick", "rapid", "swift"],
            "good": ["great", "excellent", "fine"]
        }

    def are_similar(self, w1: str, w2: str) -> bool:
        """判断两词是否语义相似"""
        w1, w2 = w1.lower(), w2.lower()
        if w1 == w2:
            return True
        if w1 in self.synonyms and w2 in self.synonyms[w1]:
            return True
        if w2 in self.synonyms and w1 in self.synonyms[w2]:
            return True
        return False


class RuleChainer:
    """规则链推理 - 链式规则推导"""

    def __init__(self):
        self.rules: List[Tuple[str, str]] = []

    def add_rule(self, condition: str, result: str):
        self.rules.append((condition.lower(), result.lower()))

    def chain(self, start: str, max_depth: int = 5) -> List[str]:
        """链式推导"""
        chain = [start.lower()]
        current = start.lower()
        for _ in range(max_depth):
            found = False
            for cond, res in self.rules:
                if cond == current:
                    chain.append(res)
                    current = res
                    found = True
                    break
            if not found:
                break
        return chain


class ConceptLearner:
    """概念学习器 - 从实例学习概念"""

    def __init__(self):
        self.concepts: Dict[str, List[str]] = {}

    def add_example(self, concept: str, example: str):
        key = concept.lower()
        if key not in self.concepts:
            self.concepts[key] = []
        self.concepts[key].append(example.lower())

    def classify(self, item: str) -> Optional[str]:
        """分类新实例"""
        for concept, examples in self.concepts.items():
            if item.lower() in examples:
                return concept
        return None


class GoalDecomposer:
    """目标分解器 - 将复杂目标分解为子目标"""

    def __init__(self):
        self.goals: List[Dict] = []

    def decompose(self, goal: str) -> List[str]:
        """分解目标"""
        subgoals = []
        words = goal.split()
        if "and" in words:
            idx = words.index("and")
            subgoals.append(" ".join(words[:idx]))
            subgoals.append(" ".join(words[idx+1:]))
        else:
            subgoals.append(goal)
        return subgoals

    def prioritize(self, goals: List[str]) -> List[str]:
        """按优先级排序"""
        return sorted(goals, key=len)


class MemoryReasoner:
    """记忆推理 - 基于记忆的推理"""

    def __init__(self):
        self.short_term: List[str] = []
        self.long_term: Dict[str, str] = {}

    def remember(self, fact: str, permanent: bool = False):
        if permanent:
            self.long_term[fact.lower()] = fact
        else:
            self.short_term.append(fact)
            if len(self.short_term) > 10:
                self.short_term.pop(0)

    def recall(self, query: str) -> List[str]:
        results = []
        q = query.lower()
        for f in self.short_term:
            if q in f.lower():
                results.append(f)
        for k, v in self.long_term.items():
            if q in k:
                results.append(v)
        return results


class AttentionReasoner:
    """注意力推理 - 聚焦重要信息"""

    def __init__(self):
        self.focus: List[str] = []

    def attend(self, items: List[str], query: str) -> List[str]:
        """聚焦相关项"""
        q = query.lower()
        return [i for i in items if q in i.lower()][:5]


class EvidenceReasoner:
    """证据推理 - 基于证据的推理"""

    def __init__(self):
        self.evidence: Dict[str, List[str]] = {}

    def add_evidence(self, claim: str, ev: str):
        key = claim.lower()
        if key not in self.evidence:
            self.evidence[key] = []
        self.evidence[key].append(ev)

    def support(self, claim: str) -> float:
        evs = self.evidence.get(claim.lower(), [])
        return min(1.0, len(evs) * 0.25)


class ReasoningChain:
    """推理链 - 多步推理追踪"""

    def __init__(self):
        self.chain: List[Dict] = []

    def add_step(self, premise: str, conclusion: str, rule: str):
        self.chain.append({
            "premise": premise,
            "conclusion": conclusion,
            "rule": rule
        })

    def trace(self) -> str:
        return " -> ".join(s["conclusion"] for s in self.chain)


class LogicalReasoner:
    """逻辑推理 - 命题逻辑"""

    def __init__(self):
        self.propositions: Dict[str, bool] = {}

    def assert_prop(self, name: str, value: bool):
        self.propositions[name.lower()] = value

    def and_op(self, a: str, b: str) -> bool:
        return self.propositions.get(a.lower(), False) and self.propositions.get(b.lower(), False)

    def or_op(self, a: str, b: str) -> bool:
        return self.propositions.get(a.lower(), False) or self.propositions.get(b.lower(), False)

    def not_op(self, a: str) -> bool:
        return not self.propositions.get(a.lower(), False)

    def implies(self, a: str, b: str) -> bool:
        return not self.propositions.get(a.lower(), False) or self.propositions.get(b.lower(), False)


class SetReasoner:
    """集合推理"""

    def __init__(self):
        self.sets: Dict[str, Set[str]] = {}

    def add_set(self, name: str, items: List[str]):
        self.sets[name.lower()] = set(i.lower() for i in items)

    def union(self, a: str, b: str) -> Set[str]:
        return self.sets.get(a.lower(), set()) | self.sets.get(b.lower(), set())

    def intersect(self, a: str, b: str) -> Set[str]:
        return self.sets.get(a.lower(), set()) & self.sets.get(b.lower(), set())

    def is_subset(self, a: str, b: str) -> bool:
        return self.sets.get(a.lower(), set()) <= self.sets.get(b.lower(), set())


class QuantifierReasoner:
    """量词推理 - 全称/存在"""

    def __init__(self):
        self.domain: List[str] = []
        self.predicates: Dict[str, Set[str]] = {}

    def set_domain(self, items: List[str]):
        self.domain = [i.lower() for i in items]

    def add_predicate(self, name: str, items: List[str]):
        self.predicates[name.lower()] = set(i.lower() for i in items)

    def forall(self, pred: str) -> bool:
        """全称量词"""
        p = self.predicates.get(pred.lower(), set())
        return all(d in p for d in self.domain)

    def exists(self, pred: str) -> bool:
        """存在量词"""
        p = self.predicates.get(pred.lower(), set())
        return any(d in p for d in self.domain)


class RelationReasoner:
    """关系推理"""

    def __init__(self):
        self.relations: Dict[str, List[Tuple[str, str]]] = {}

    def add_relation(self, name: str, a: str, b: str):
        if name not in self.relations:
            self.relations[name] = []
        self.relations[name].append((a.lower(), b.lower()))

    def is_related(self, name: str, a: str, b: str) -> bool:
        return (a.lower(), b.lower()) in self.relations.get(name, [])


class TransitiveReasoner:
    """传递性推理"""

    def __init__(self):
        self.pairs: List[Tuple[str, str]] = []

    def add(self, a: str, b: str):
        self.pairs.append((a.lower(), b.lower()))

    def is_transitive(self, a: str, c: str) -> bool:
        """检查 a->b->c 是否成立"""
        for x, y in self.pairs:
            if x == a.lower():
                for x2, y2 in self.pairs:
                    if x2 == y and y2 == c.lower():
                        return True
        return False


class SymmetryReasoner:
    """对称性推理"""

    def __init__(self):
        self.symmetric: List[Tuple[str, str]] = []

    def add(self, a: str, b: str):
        self.symmetric.append((a.lower(), b.lower()))
        self.symmetric.append((b.lower(), a.lower()))

    def is_symmetric(self, a: str, b: str) -> bool:
        return (a.lower(), b.lower()) in self.symmetric


class ReflexiveReasoner:
    """自反性推理"""

    def __init__(self):
        self.reflexive: Set[str] = set()

    def add(self, a: str):
        self.reflexive.add(a.lower())

    def is_reflexive(self, a: str) -> bool:
        return a.lower() in self.reflexive


class ComparisonReasoner:
    """比较推理"""

    def __init__(self):
        self.values: Dict[str, float] = {}

    def set_value(self, item: str, val: float):
        self.values[item.lower()] = val

    def compare(self, a: str, b: str) -> str:
        va = self.values.get(a.lower(), 0)
        vb = self.values.get(b.lower(), 0)
        if va > vb:
            return "greater"
        elif va < vb:
            return "less"
        return "equal"


class OrderReasoner:
    """顺序推理"""

    def __init__(self):
        self.order: List[str] = []

    def set_order(self, items: List[str]):
        self.order = [i.lower() for i in items]

    def before(self, a: str, b: str) -> bool:
        try:
            return self.order.index(a.lower()) < self.order.index(b.lower())
        except ValueError:
            return False


class CategoryReasoner:
    """类别推理"""

    def __init__(self):
        self.categories: Dict[str, Set[str]] = {}

    def add_member(self, cat: str, item: str):
        if cat.lower() not in self.categories:
            self.categories[cat.lower()] = set()
        self.categories[cat.lower()].add(item.lower())

    def is_member(self, cat: str, item: str) -> bool:
        return item.lower() in self.categories.get(cat.lower(), set())


class PartWholeReasoner:
    """部分-整体推理"""

    def __init__(self):
        self.parts: Dict[str, List[str]] = {}

    def add_part(self, whole: str, part: str):
        if whole.lower() not in self.parts:
            self.parts[whole.lower()] = []
        self.parts[whole.lower()].append(part.lower())

    def get_parts(self, whole: str) -> List[str]:
        return self.parts.get(whole.lower(), [])


class PropertyReasoner:
    """属性推理"""

    def __init__(self):
        self.props: Dict[str, Dict[str, str]] = {}

    def set_prop(self, obj: str, prop: str, val: str):
        if obj.lower() not in self.props:
            self.props[obj.lower()] = {}
        self.props[obj.lower()][prop.lower()] = val

    def get_prop(self, obj: str, prop: str) -> Optional[str]:
        return self.props.get(obj.lower(), {}).get(prop.lower())


class ActionReasoner:
    """动作推理"""

    def __init__(self):
        self.actions: Dict[str, Dict] = {}

    def define_action(self, name: str, precond: List[str], effect: List[str]):
        self.actions[name.lower()] = {"precond": precond, "effect": effect}

    def can_execute(self, name: str, state: Set[str]) -> bool:
        act = self.actions.get(name.lower())
        if not act:
            return False
        return all(p.lower() in state for p in act["precond"])


class StateReasoner:
    """状态推理"""

    def __init__(self):
        self.state: Set[str] = set()

    def add(self, fact: str):
        self.state.add(fact.lower())

    def remove(self, fact: str):
        self.state.discard(fact.lower())

    def holds(self, fact: str) -> bool:
        return fact.lower() in self.state


class GoalReasoner:
    """目标推理"""

    def __init__(self):
        self.goals: List[str] = []
        self.achieved: Set[str] = set()

    def add_goal(self, g: str):
        self.goals.append(g.lower())

    def achieve(self, g: str):
        self.achieved.add(g.lower())

    def pending(self) -> List[str]:
        return [g for g in self.goals if g not in self.achieved]


class BeliefReasoner:
    """信念推理"""

    def __init__(self):
        self.beliefs: Dict[str, float] = {}

    def believe(self, fact: str, conf: float):
        self.beliefs[fact.lower()] = conf

    def strength(self, fact: str) -> float:
        return self.beliefs.get(fact.lower(), 0.0)
