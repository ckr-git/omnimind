"""知识图谱 - 天网知识库"""

import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional


class KnowledgeGraph:
    """知识图谱 - 支持持久化"""

    def __init__(self, storage_path: str = None):
        self.nodes = {}
        self.edges = []
        self.storage_path = Path(storage_path) if storage_path else None
        self._init_base_knowledge()
        self._load_learned()

    def _init_base_knowledge(self):
        """初始化基础知识"""
        # Programming languages
        self.add_node("python", {
            "type": "language",
            "desc": "High-level programming language, clean and readable, widely used in AI, Web, and Data Science",
            "created": "1991",
            "creator": "Guido van Rossum"
        })
        self.add_node("javascript", {
            "type": "language",
            "desc": "Core language for web frontend, also used for backend with Node.js",
            "created": "1995"
        })
        self.add_node("java", {
            "type": "language",
            "desc": "Cross-platform object-oriented language, widely used in enterprise applications",
            "created": "1995"
        })

        # AI concepts
        self.add_node("ai", {
            "type": "field",
            "desc": "Artificial Intelligence is the field of computer science focused on creating systems that can perform tasks requiring human intelligence, such as learning, reasoning, problem-solving, and understanding language",
            "alias": ["artificial intelligence"]
        })
        self.add_node("machine_learning", {
            "type": "field",
            "desc": "A subset of AI where systems learn patterns from data to make predictions or decisions without being explicitly programmed",
            "parent": "ai"
        })
        self.add_node("deep_learning", {
            "type": "field",
            "desc": "A subset of machine learning using multi-layer neural networks to learn complex patterns from large amounts of data",
            "parent": "machine_learning"
        })

        # 关系
        self.add_edge("python", "used_for", "ai")
        self.add_edge("python", "used_for", "machine_learning")
        self.add_edge("machine_learning", "is_part_of", "ai")
        self.add_edge("deep_learning", "is_part_of", "machine_learning")

        # Neural networks
        self.add_node("neural_network", {
            "type": "concept",
            "desc": "Computing system inspired by biological neural networks, foundation of deep learning",
            "alias": ["nn", "neural net"]
        })
        self.add_node("cnn", {
            "type": "model",
            "desc": "Specialized for image processing and computer vision",
            "alias": ["convolutional neural network"]
        })
        self.add_node("transformer", {
            "type": "model",
            "desc": "Architecture using self-attention, foundation of modern LLMs like GPT and BERT"
        })

        # More relations
        self.add_edge("neural_network", "is_part_of", "deep_learning")
        self.add_edge("cnn", "is_type_of", "neural_network")
        self.add_edge("transformer", "is_type_of", "neural_network")

        # LLM concepts
        self.add_node("llm", {
            "type": "concept",
            "desc": "AI trained on massive text data to understand and generate language",
            "alias": ["large language model"]
        })
        self.add_node("gpt", {
            "type": "model",
            "desc": "OpenAI's language model series based on transformer architecture"
        })
        self.add_edge("llm", "uses", "transformer")
        self.add_edge("gpt", "is_type_of", "llm")

        # NLP
        self.add_node("nlp", {
            "type": "field",
            "desc": "AI field focused on interaction between computers and human language",
            "alias": ["natural language processing"]
        })
        self.add_edge("nlp", "is_part_of", "ai")
        self.add_edge("llm", "used_for", "nlp")

        # Data Science
        self.add_node("data_science", {
            "type": "field",
            "desc": "Interdisciplinary field using statistics, algorithms to extract insights from data"
        })
        self.add_node("pandas", {
            "type": "library",
            "desc": "Python library for data manipulation and analysis"
        })
        self.add_edge("data_science", "uses", "python")
        self.add_edge("pandas", "used_for", "data_science")

        # 常识知识 - 自然现象
        self._init_common_sense()

    def add_node(self, name: str, data: Dict = None):
        self.nodes[name.lower()] = data or {}

    def add_edge(self, src: str, rel: str, dst: str):
        self.edges.append((src.lower(), rel, dst.lower()))

    def query(self, node: str) -> List[Tuple]:
        node = node.lower()
        return [e for e in self.edges if e[0] == node or e[2] == node]

    def get_node(self, name: str) -> Optional[Dict]:
        return self.nodes.get(name.lower())

    def search(self, keyword: str) -> List[str]:
        """搜索包含关键词的节点"""
        keyword = keyword.lower()
        results = []
        for name, data in self.nodes.items():
            if keyword in name:
                results.append(name)
            elif "alias" in data:
                for alias in data["alias"]:
                    if keyword in alias.lower():
                        results.append(name)
                        break
        return results

    def explain(self, name: str) -> str:
        """解释一个概念"""
        node = self.get_node(name)
        if not node:
            matches = self.search(name)
            if matches:
                node = self.get_node(matches[0])
                name = matches[0]

        if not node:
            return None

        desc = node.get("desc", "")
        node_type = node.get("type", "unknown")

        relations = self.query(name)
        rel_text = ""
        if relations:
            rel_parts = []
            for src, rel, dst in relations:
                if src == name.lower():
                    formatted_dst = dst.replace('_', ' ')
                    if len(formatted_dst) <= 3:
                        formatted_dst = formatted_dst.upper()
                    else:
                        formatted_dst = formatted_dst.title()
                    rel_parts.append(f"{formatted_dst}")
            if rel_parts:
                rel_text = f" Used in {', '.join(rel_parts[:2])}."

        if node_type == "learned":
            # 格式化学习的知识名称
            if len(name) <= 3:
                fmt_name = name.upper()
            else:
                fmt_name = name.replace('_', ' ').title()
            return f"{fmt_name} is {desc}."

        # 检查是否有学习的补充知识
        learned_desc = node.get("learned_desc")

        # 格式化名称：短词大写，长词首字母大写
        if len(name) <= 3:
            formatted_name = name.upper()
        else:
            formatted_name = name.replace('_', ' ').title()

        # 确保描述以句号结尾
        if desc and not desc.endswith('.'):
            desc += '.'

        # 融合学习的知识
        if learned_desc:
            return f"{formatted_name} ({learned_desc}) is a {node_type}. {desc}{rel_text}"

        return f"{formatted_name} is a {node_type}. {desc}{rel_text}"

    def _load_learned(self):
        """加载已学习的知识"""
        if self.storage_path and self.storage_path.exists():
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                for name, info in data.get("nodes", {}).items():
                    if name not in self.nodes:
                        self.nodes[name] = info

    def _save_learned(self):
        """保存学习的知识"""
        if not self.storage_path:
            return
        learned = {k: v for k, v in self.nodes.items() if v.get("type") == "learned"}
        data = {"nodes": learned}
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def learn(self, name: str, desc: str):
        """学习新知识并持久化"""
        name_lower = name.lower()
        existing = self.nodes.get(name_lower)
        if existing and existing.get("type") != "learned":
            # 已有基础知识，添加为补充而非覆盖
            existing["learned_desc"] = desc
        else:
            self.add_node(name, {"type": "learned", "desc": desc})
        self._save_learned()

    def _init_common_sense(self):
        """初始化常识知识"""
        # 自然现象
        self.add_node("sky_blue", {
            "type": "phenomenon",
            "desc": "The sky appears blue because of Rayleigh scattering. Sunlight contains all colors, but blue light has a shorter wavelength and scatters more when it hits air molecules, making the sky look blue.",
            "alias": ["blue sky", "why sky blue"]
        })
        self.add_node("rainbow", {
            "type": "phenomenon",
            "desc": "A rainbow forms when sunlight is refracted, dispersed and reflected inside water droplets, splitting white light into its spectrum of colors."
        })
        self.add_node("gravity", {
            "type": "force",
            "desc": "The force that attracts objects with mass toward each other. On Earth, it pulls everything toward the center at 9.8 m/s²."
        })
        self.add_node("water", {
            "type": "substance",
            "desc": "H2O, essential for life. It exists as liquid, ice, or vapor. Covers 71% of Earth's surface."
        })
        self.add_node("sun", {
            "type": "star",
            "desc": "The star at the center of our solar system. It provides light and heat essential for life on Earth."
        })
        self.add_node("moon", {
            "type": "satellite",
            "desc": "Earth's natural satellite. It causes tides and reflects sunlight to illuminate night."
        })
        # 基础概念
        self.add_node("time", {
            "type": "concept",
            "desc": "The indefinite continued progress of existence. Measured in seconds, minutes, hours, days."
        })
        self.add_node("life", {
            "type": "concept",
            "desc": "The condition that distinguishes animals and plants from inorganic matter, including growth, reproduction, and response to stimuli."
        })
        self.add_node("learning", {
            "type": "process",
            "desc": "The acquisition of knowledge or skills through study, experience, or teaching. It involves iterative practice and feedback."
        })
        self.add_node("programming", {
            "type": "skill",
            "desc": "The process of creating computer software using programming languages. Start with basics like variables, loops, and functions, then practice building projects."
        })

        # 数学概念
        self.add_node("mathematics", {
            "type": "field",
            "desc": "The abstract science of number, quantity, and space. Foundation for science and engineering."
        })
        self.add_node("algebra", {
            "type": "branch",
            "desc": "Branch of mathematics dealing with symbols and rules for manipulating them."
        })
        self.add_node("calculus", {
            "type": "branch",
            "desc": "Mathematical study of continuous change, including derivatives and integrals."
        })
        self.add_edge("algebra", "is_part_of", "mathematics")
        self.add_edge("calculus", "is_part_of", "mathematics")

        # 科学概念
        self.add_node("physics", {
            "type": "field",
            "desc": "Natural science studying matter, energy, and their interactions."
        })
        self.add_node("chemistry", {
            "type": "field",
            "desc": "Science of matter composition, structure, properties, and change."
        })
        self.add_node("biology", {
            "type": "field",
            "desc": "Science of life and living organisms, including structure and function."
        })

        # 哲学概念
        self.add_node("logic", {
            "type": "field",
            "desc": "Study of valid reasoning and argumentation. Foundation of mathematics and computer science."
        })
        self.add_node("reasoning", {
            "type": "process",
            "desc": "The process of thinking about something in a logical way to form conclusions."
        })
        self.add_edge("reasoning", "uses", "logic")

        # 计算机科学概念
        self.add_node("algorithm", {
            "type": "concept",
            "desc": "A step-by-step procedure for solving a problem or accomplishing a task."
        })
        self.add_node("data_structure", {
            "type": "concept",
            "desc": "A way of organizing and storing data for efficient access and modification."
        })
        self.add_edge("algorithm", "uses", "data_structure")

        # 认知概念
        self.add_node("intelligence", {
            "type": "concept",
            "desc": "The ability to acquire and apply knowledge and skills."
        })
        self.add_node("consciousness", {
            "type": "concept",
            "desc": "The state of being aware of one's surroundings and mental processes."
        })
        self.add_edge("ai", "simulates", "intelligence")
