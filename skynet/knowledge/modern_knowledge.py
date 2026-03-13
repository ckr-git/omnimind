"""现代知识库 - AI、科技、编程等现代知识

包含:
1. 人工智能知识
2. 编程技术知识
3. 互联网/数字知识
4. 科学前沿知识
5. 世界格局知识
"""

from .knowledge_schema import KnowledgeLevel, KnowledgeCategory

# ========== 人工智能知识 ==========

AI_KNOWLEDGE = [
    # 基础概念
    "人工智能(AI)是计算机科学的分支，致力于创建能模拟人类智能的系统",
    "机器学习是AI的子领域，让计算机从数据中学习而非显式编程",
    "深度学习是机器学习的子集，使用多层神经网络处理复杂模式",
    "神经网络是受人脑启发的计算模型，由相互连接的节点组成",

    # 大语言模型
    "大语言模型(LLM)是在海量文本上训练的AI模型，能理解和生成自然语言",
    "GPT是OpenAI开发的生成式预训练Transformer模型系列",
    "Claude是Anthropic开发的AI助手，注重安全性和有用性",
    "Transformer是2017年提出的神经网络架构，是现代LLM的基础",
    "注意力机制让模型能关注输入中最相关的部分",

    # AI公司
    "OpenAI是开发GPT和ChatGPT的人工智能研究公司",
    "Anthropic是开发Claude的AI安全公司，由前OpenAI成员创立",
    "Google DeepMind是谷歌的AI研究实验室，开发了AlphaGo",
    "Meta AI是Meta公司的AI研究部门，开发了LLaMA模型",

    # AI应用
    "ChatGPT是基于GPT的对话AI，2022年发布后引发AI热潮",
    "DALL-E是OpenAI的图像生成AI，能根据文字描述创建图像",
    "Stable Diffusion是开源的图像生成模型",
    "Midjourney是流行的AI图像生成服务",

    # AI概念
    "提示工程是设计有效AI提示词的技术",
    "RAG是检索增强生成，结合检索和生成提高AI回答质量",
    "微调是在预训练模型基础上针对特定任务进行训练",
    "RLHF是基于人类反馈的强化学习，用于对齐AI行为",
]

AI_KNOWLEDGE_EN = [
    "Artificial Intelligence (AI) is a branch of computer science",
    "Machine Learning enables computers to learn from data",
    "Deep Learning uses multi-layer neural networks",
    "Large Language Models (LLMs) are trained on massive text data",
    "Transformer architecture is the foundation of modern LLMs",
    "GPT stands for Generative Pre-trained Transformer",
    "Claude is an AI assistant developed by Anthropic",
]

# ========== 编程技术知识 ==========

PROGRAMMING_KNOWLEDGE = [
    # 编程语言
    "Python是最流行的编程语言之一，以简洁易读著称",
    "Python is a popular programming language known for its simplicity",
    "Python was created by Guido van Rossum in 1991",
    "JavaScript是Web开发的核心语言，可在浏览器和服务器运行",
    "TypeScript是JavaScript的超集，添加了静态类型",
    "Rust是注重安全和性能的系统编程语言",
    "Go是Google开发的编程语言，适合并发编程",

    # 框架和工具
    "React是Meta开发的前端JavaScript库",
    "Vue是渐进式JavaScript框架",
    "Node.js让JavaScript可以在服务器端运行",
    "Docker是容器化平台，简化应用部署",
    "Kubernetes是容器编排系统，管理容器化应用",

    # 开发概念
    "Git是分布式版本控制系统",
    "GitHub是最大的代码托管平台",
    "CI/CD是持续集成和持续部署的缩写",
    "API是应用程序编程接口",
    "REST是一种Web服务架构风格",
]

# ========== 互联网/数字知识 ==========

INTERNET_KNOWLEDGE = [
    # 社交媒体
    "微信是中国最大的社交平台，月活用户超过10亿",
    "抖音是字节跳动的短视频平台，海外版为TikTok",
    "Twitter已更名为X，是全球性社交媒体平台",

    # 加密货币
    "比特币是第一个去中心化加密货币，2009年创建",
    "以太坊是支持智能合约的区块链平台",
    "区块链是分布式账本技术",

    # 云计算
    "AWS是亚马逊云服务，全球最大云平台",
    "阿里云是中国最大的云计算服务商",
    "云计算提供按需计算资源服务",
]

# ========== 科学前沿知识 ==========

SCIENCE_KNOWLEDGE = [
    # 量子计算
    "量子计算机利用量子力学原理进行计算",
    "量子比特可以同时处于0和1的叠加态",

    # 生物技术
    "CRISPR是基因编辑技术，可精确修改DNA",
    "mRNA疫苗是新型疫苗技术，用于COVID-19疫苗",

    # 太空探索
    "SpaceX是马斯克创立的太空探索公司",
    "星链是SpaceX的卫星互联网项目",
    "There are eight planets in the solar system",
    "The solar system has eight planets",

    # 新能源
    "电动汽车使用电池驱动，减少碳排放",
    "特斯拉是全球领先的电动汽车制造商",
]

# ========== 世界格局知识 ==========

WORLD_KNOWLEDGE = [
    # 国际组织
    "联合国是最大的国际组织，总部在纽约",
    "世界贸易组织(WTO)管理国际贸易规则",
    "G20是二十国集团，代表主要经济体",

    # 经济
    "GDP是国内生产总值，衡量经济规模",
    "美元是全球主要储备货币",
    "人民币是中国的法定货币",
]

# ========== 导出函数 ==========

def get_ai_knowledge() -> list:
    """获取AI知识"""
    return AI_KNOWLEDGE + AI_KNOWLEDGE_EN

def get_programming_knowledge() -> list:
    """获取编程知识"""
    return PROGRAMMING_KNOWLEDGE

def get_internet_knowledge() -> list:
    """获取互联网知识"""
    return INTERNET_KNOWLEDGE

def get_science_knowledge() -> list:
    """获取科学知识"""
    return SCIENCE_KNOWLEDGE

def get_world_knowledge() -> list:
    """获取世界知识"""
    return WORLD_KNOWLEDGE

def get_all_modern_knowledge() -> list:
    """获取所有现代知识"""
    all_knowledge = []
    all_knowledge.extend(AI_KNOWLEDGE)
    all_knowledge.extend(AI_KNOWLEDGE_EN)
    all_knowledge.extend(PROGRAMMING_KNOWLEDGE)
    all_knowledge.extend(INTERNET_KNOWLEDGE)
    all_knowledge.extend(SCIENCE_KNOWLEDGE)
    all_knowledge.extend(WORLD_KNOWLEDGE)
    return all_knowledge
