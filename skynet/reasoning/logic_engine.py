"""符号推理引擎 - 真正的逻辑推理

支持:
- 前向链推理 (Forward Chaining)
- 后向链推理 (Backward Chaining)
- 一阶谓词逻辑子集
- 三段论推理
"""

from typing import List, Dict, Set, Optional, Tuple, Callable
from dataclasses import dataclass, field
from enum import Enum
import re


class TermType(Enum):
    CONSTANT = "constant"  # 常量: socrates
    VARIABLE = "variable"  # 变量: ?X
    PREDICATE = "predicate"  # 谓词: human(?X)


@dataclass
class Term:
    """逻辑项"""
    name: str
    type: TermType
    args: List['Term'] = field(default_factory=list)

    def __hash__(self):
        return hash((self.name, self.type, tuple(self.args)))

    def __eq__(self, other):
        if not isinstance(other, Term):
            return False
        return self.name == other.name and self.type == other.type

    def __repr__(self):
        if self.type == TermType.PREDICATE:
            args_str = ", ".join(str(a) for a in self.args)
            return f"{self.name}({args_str})"
        return self.name


@dataclass
class Rule:
    """推理规则: IF conditions THEN conclusion"""
    conditions: List[Term]  # 前提
    conclusion: Term  # 结论
    name: str = ""
    confidence: float = 1.0

    def __repr__(self):
        conds = " AND ".join(str(c) for c in self.conditions)
        return f"{self.name}: IF {conds} THEN {self.conclusion}"


class Unifier:
    """合一算法 - 变量绑定"""

    @staticmethod
    def unify(t1: Term, t2: Term, bindings: Dict[str, Term] = None) -> Optional[Dict[str, Term]]:
        """尝试合一两个项，返回变量绑定"""
        if bindings is None:
            bindings = {}

        # 应用已有绑定
        t1 = Unifier._apply_bindings(t1, bindings)
        t2 = Unifier._apply_bindings(t2, bindings)

        # 相同则成功
        if t1 == t2 and t1.args == t2.args:
            return bindings

        # 变量可以绑定到任何项
        if t1.type == TermType.VARIABLE:
            return Unifier._bind(t1.name, t2, bindings)
        if t2.type == TermType.VARIABLE:
            return Unifier._bind(t2.name, t1, bindings)

        # 谓词需要名称相同且参数可合一
        if t1.type == TermType.PREDICATE and t2.type == TermType.PREDICATE:
            if t1.name != t2.name or len(t1.args) != len(t2.args):
                return None
            for a1, a2 in zip(t1.args, t2.args):
                bindings = Unifier.unify(a1, a2, bindings)
                if bindings is None:
                    return None
            return bindings

        return None

    @staticmethod
    def _bind(var: str, term: Term, bindings: Dict[str, Term]) -> Dict[str, Term]:
        """绑定变量"""
        if var in bindings:
            return Unifier.unify(bindings[var], term, bindings)
        new_bindings = bindings.copy()
        new_bindings[var] = term
        return new_bindings

    @staticmethod
    def _apply_bindings(term: Term, bindings: Dict[str, Term]) -> Term:
        """应用绑定到项"""
        if term.type == TermType.VARIABLE and term.name in bindings:
            return bindings[term.name]
        if term.type == TermType.PREDICATE:
            new_args = [Unifier._apply_bindings(a, bindings) for a in term.args]
            return Term(term.name, term.type, new_args)
        return term


class KnowledgeBase:
    """知识库 - 存储事实和规则"""

    def __init__(self):
        self.facts: Set[str] = set()  # 已知事实的字符串表示
        self.fact_terms: List[Term] = []  # 事实的Term表示
        self.rules: List[Rule] = []

    def add_fact(self, fact: Term):
        """添加事实"""
        fact_str = str(fact)
        if fact_str not in self.facts:
            self.facts.add(fact_str)
            self.fact_terms.append(fact)

    def add_rule(self, rule: Rule):
        """添加规则"""
        self.rules.append(rule)

    def has_fact(self, fact: Term) -> bool:
        """检查事实是否存在"""
        return str(fact) in self.facts

    def query(self, pattern: Term) -> List[Dict[str, Term]]:
        """查询匹配模式的事实，返回所有绑定"""
        results = []
        for fact in self.fact_terms:
            bindings = Unifier.unify(pattern, fact)
            if bindings is not None:
                results.append(bindings)
        return results


class LogicEngine:
    """逻辑推理引擎"""

    def __init__(self):
        self.kb = KnowledgeBase()
        self.inference_trace: List[str] = []

    def add_fact(self, predicate: str, *args: str):
        """添加事实: add_fact("human", "socrates")"""
        term_args = [Term(a, TermType.CONSTANT) for a in args]
        fact = Term(predicate, TermType.PREDICATE, term_args)
        self.kb.add_fact(fact)

    def add_rule(self, name: str, conditions: List[Tuple[str, ...]], conclusion: Tuple[str, ...]):
        """添加规则
        add_rule("mortality", [("human", "?X")], ("mortal", "?X"))
        """
        cond_terms = []
        for cond in conditions:
            pred = cond[0]
            args = [self._parse_arg(a) for a in cond[1:]]
            cond_terms.append(Term(pred, TermType.PREDICATE, args))

        conc_pred = conclusion[0]
        conc_args = [self._parse_arg(a) for a in conclusion[1:]]
        conc_term = Term(conc_pred, TermType.PREDICATE, conc_args)

        rule = Rule(cond_terms, conc_term, name)
        self.kb.add_rule(rule)

    def _parse_arg(self, arg: str) -> Term:
        """解析参数"""
        if arg.startswith("?"):
            return Term(arg, TermType.VARIABLE)
        return Term(arg, TermType.CONSTANT)

    def forward_chain(self, max_iterations: int = 100) -> List[Term]:
        """前向链推理 - 从事实推导新事实"""
        self.inference_trace = []
        new_facts = []
        iteration = 0

        while iteration < max_iterations:
            iteration += 1
            derived_any = False

            for rule in self.kb.rules:
                # 尝试匹配规则的所有条件
                bindings_list = self._match_conditions(rule.conditions, {})

                for bindings in bindings_list:
                    # 应用绑定得到结论
                    conclusion = Unifier._apply_bindings(rule.conclusion, bindings)

                    if not self.kb.has_fact(conclusion):
                        self.kb.add_fact(conclusion)
                        new_facts.append(conclusion)
                        derived_any = True
                        trace = f"[{rule.name}] {rule.conditions} => {conclusion}"
                        self.inference_trace.append(trace)

            if not derived_any:
                break

        return new_facts

    def _match_conditions(self, conditions: List[Term], bindings: Dict[str, Term]) -> List[Dict[str, Term]]:
        """递归匹配所有条件"""
        if not conditions:
            return [bindings]

        first_cond = Unifier._apply_bindings(conditions[0], bindings)
        rest_conds = conditions[1:]
        results = []

        for fact in self.kb.fact_terms:
            new_bindings = Unifier.unify(first_cond, fact, bindings.copy())
            if new_bindings is not None:
                sub_results = self._match_conditions(rest_conds, new_bindings)
                results.extend(sub_results)

        return results

    def backward_chain(self, goal: Tuple[str, ...], depth: int = 10) -> List[Dict[str, Term]]:
        """后向链推理 - 从目标反向查找"""
        goal_term = Term(
            goal[0], TermType.PREDICATE,
            [self._parse_arg(a) for a in goal[1:]]
        )
        return self._prove(goal_term, {}, depth)

    def _prove(self, goal: Term, bindings: Dict[str, Term], depth: int) -> List[Dict[str, Term]]:
        """递归证明目标"""
        if depth <= 0:
            return []

        goal = Unifier._apply_bindings(goal, bindings)
        results = []

        # 1. 尝试直接匹配事实
        for fact in self.kb.fact_terms:
            new_bindings = Unifier.unify(goal, fact, bindings.copy())
            if new_bindings is not None:
                results.append(new_bindings)

        # 2. 尝试通过规则证明
        for rule in self.kb.rules:
            rule_bindings = Unifier.unify(goal, rule.conclusion, bindings.copy())
            if rule_bindings is not None:
                sub_results = self._prove_all(rule.conditions, rule_bindings, depth - 1)
                results.extend(sub_results)

        return results

    def _prove_all(self, goals: List[Term], bindings: Dict[str, Term], depth: int) -> List[Dict[str, Term]]:
        """证明所有子目标"""
        if not goals:
            return [bindings]

        first_goal = goals[0]
        rest_goals = goals[1:]
        results = []

        for new_bindings in self._prove(first_goal, bindings, depth):
            sub_results = self._prove_all(rest_goals, new_bindings, depth)
            results.extend(sub_results)

        return results

    def query(self, predicate: str, *args: str) -> bool:
        """查询是否可证明"""
        results = self.backward_chain((predicate, *args))
        return len(results) > 0

    def query_var(self, predicate: str, *args: str) -> List[str]:
        """查询变量绑定"""
        results = self.backward_chain((predicate, *args))
        answers = []
        for bindings in results:
            for var, term in bindings.items():
                if var.startswith("?"):
                    answers.append(str(term))
        return list(set(answers))

    def explain(self, predicate: str, *args: str) -> str:
        """解释推理过程"""
        self.forward_chain()
        if self.query(predicate, *args):
            trace = "\n".join(self.inference_trace)
            return f"证明成功:\n{trace}" if trace else "直接事实"
        return "无法证明"


class NLParser:
    """自然语言到逻辑的解析器"""

    def __init__(self):
        self.patterns = [
            # "All X are Y" -> human(?X) => mortal(?X)
            (r"all (\w+)s? are (\w+)", self._parse_universal),
            # "X is Y" -> Y(X)
            (r"(\w+) is (?:a |an )?(\w+)", self._parse_is_a),
            # "Is X Y?" -> query Y(X)
            (r"is (\w+) (?:a |an )?(\w+)\??", self._parse_query),
        ]

    def _parse_universal(self, match) -> Tuple[str, List, Tuple]:
        """解析全称量词: All humans are mortal"""
        subject = match.group(1).lower()
        # 去掉复数后缀
        if subject.endswith('s') and len(subject) > 2:
            subject = subject[:-1]
        predicate = match.group(2).lower()
        return ("rule", [(subject, "?X")], (predicate, "?X"))

    def _parse_is_a(self, match) -> Tuple[str, str, str]:
        """解析 is-a: Socrates is human"""
        entity = match.group(1).lower()
        category = match.group(2).lower()
        return ("fact", category, entity)

    def _parse_query(self, match) -> Tuple[str, str, str]:
        """解析查询: Is Socrates mortal?"""
        entity = match.group(1).lower()
        predicate = match.group(2).lower()
        return ("query", predicate, entity)

    def parse(self, text: str) -> Optional[Tuple]:
        """解析自然语言"""
        text = text.strip()
        for pattern, handler in self.patterns:
            match = re.match(pattern, text, re.IGNORECASE)
            if match:
                return handler(match)
        return None


class NLReasoner:
    """自然语言推理器 - 整合解析和推理"""

    def __init__(self):
        self.engine = LogicEngine()
        self.parser = NLParser()

    def tell(self, statement: str) -> str:
        """告知事实或规则"""
        parsed = self.parser.parse(statement)
        if not parsed:
            return f"无法解析: {statement}"

        if parsed[0] == "fact":
            _, predicate, entity = parsed
            self.engine.add_fact(predicate, entity)
            return f"已学习: {predicate}({entity})"

        elif parsed[0] == "rule":
            _, conditions, conclusion = parsed
            name = f"rule_{len(self.engine.kb.rules)}"
            self.engine.add_rule(name, conditions, conclusion)
            return f"已学习规则: {conditions} => {conclusion}"

        return "未知类型"

    def ask(self, question: str) -> str:
        """提问"""
        parsed = self.parser.parse(question)
        if not parsed:
            return f"无法解析问题: {question}"

        if parsed[0] == "query":
            _, predicate, entity = parsed
            self.engine.forward_chain()
            if self.engine.query(predicate, entity):
                return f"是的，{entity} 是 {predicate}"
            return f"无法证明 {entity} 是 {predicate}"

        return "未知问题类型"

    def reason(self, statements: List[str], question: str) -> str:
        """完整推理流程"""
        for stmt in statements:
            self.tell(stmt)
        self.engine.forward_chain()
        return self.ask(question)


def demo_syllogism():
    """演示三段论推理"""
    engine = LogicEngine()

    # 事实: 苏格拉底是人
    engine.add_fact("human", "socrates")

    # 规则: 所有人都会死
    engine.add_rule("mortality", [("human", "?X")], ("mortal", "?X"))

    # 前向推理
    new_facts = engine.forward_chain()
    print(f"推导出: {new_facts}")

    # 查询
    result = engine.query("mortal", "socrates")
    print(f"苏格拉底会死吗? {result}")

    return result


def demo_nl_reasoning():
    """演示自然语言推理"""
    reasoner = NLReasoner()

    statements = [
        "All humans are mortal",
        "Socrates is a human"
    ]

    question = "Is Socrates mortal?"
    result = reasoner.reason(statements, question)
    print(f"问: {question}")
    print(f"答: {result}")

    return result


if __name__ == "__main__":
    print("=== 三段论推理 ===")
    demo_syllogism()
    print("\n=== 自然语言推理 ===")
    demo_nl_reasoning()
