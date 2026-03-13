"""基础知识库 - 真正正确的基础知识

包含:
1. 数学基础
2. 物理常识
3. 逻辑规则
4. 语言基础
5. 常识推理
6. 中文知识
7. 地理知识
8. 历史知识
9. 科技知识
"""

# 数学基础知识
MATH_KNOWLEDGE = [
    # 基本运算
    "One plus one equals two",
    "Two plus two equals four",
    "Three plus three equals six",
    "Five plus five equals ten",
    "Ten minus five equals five",
    "Two times three equals six",
    "Ten divided by two equals five",

    # 数学概念
    "Zero is the smallest non-negative integer",
    "Negative numbers are less than zero",
    "Even numbers are divisible by two",
    "Odd numbers are not divisible by two",
    "A prime number has exactly two factors",
    "Two is the only even prime number",

    # 几何基础
    "A triangle has three sides",
    "A square has four equal sides",
    "A circle has no corners",
    "The sum of angles in a triangle is 180 degrees",
]

# 物理常识
PHYSICS_KNOWLEDGE = [
    # 基本物理
    "Water freezes at zero degrees Celsius",
    "Water boils at 100 degrees Celsius",
    "Light travels faster than sound",
    "Gravity pulls objects toward Earth",
    "The sun rises in the east",
    "The sun sets in the west",
    "The sun is a star at the center of our solar system",

    # 物质状态
    "Ice is solid water",
    "Steam is gaseous water",
    "Metals conduct electricity",
    "Wood does not conduct electricity",

    # 自然现象
    "Rain falls from clouds",
    "Snow is frozen water crystals",
    "Lightning is electrical discharge",
    "Thunder is the sound of lightning",
    "Ice melts when temperature rises above zero degrees",
    "冰在温度高于零度时会融化",
    "冰融化是因为温度升高",
    "The sky is blue because of light scattering",
    "天空是蓝色的是因为光的散射",
    "Without the sun there would be no light and heat on Earth",
    "没有太阳地球会变得黑暗寒冷",
    "People need sleep to restore energy and health",
    "人需要睡觉是为了恢复精力和健康",
]

# 逻辑规则
LOGIC_KNOWLEDGE = [
    # 基本逻辑
    "If A equals B and B equals C then A equals C",
    "If all A are B and X is A then X is B",
    "Something cannot be true and false at the same time",
    "If A implies B and A is true then B is true",

    # 因果关系
    "Causes precede effects",
    "Every effect has a cause",
    "Correlation does not imply causation",
]

# 语言基础
LANGUAGE_KNOWLEDGE = [
    # 语法
    "A sentence has a subject and a predicate",
    "Nouns name things",
    "Verbs describe actions",
    "Adjectives describe nouns",

    # 语义
    "Synonyms have similar meanings",
    "Antonyms have opposite meanings",
    "Hot is the opposite of cold",
    "Big is the opposite of small",
    "Fast is the opposite of slow",
]

# 常识推理
COMMON_SENSE = [
    # 时间
    "Yesterday comes before today",
    "Tomorrow comes after today",
    "A day has 24 hours",
    "A week has seven days",
    "A year has 12 months",
    "Monday comes before Tuesday",
    "Tuesday comes before Wednesday",
    "Wednesday comes before Thursday",
    "Thursday comes before Friday",
    "Friday comes before Saturday",
    "Saturday comes before Sunday",
    "Sunday comes before Monday",

    # 空间
    "Up is the opposite of down",
    "Left is the opposite of right",
    "Inside is the opposite of outside",

    # 生物
    "Humans need air to breathe",
    "Humans need water to survive",
    "Humans need food for energy",
    "Plants need sunlight to grow",
    "Fish live in water",
    "Birds can fly",

    # 社会
    "Helping others is good",
    "Honesty is a virtue",
    "Learning increases knowledge",
]

# 分类层次知识 - 让推理模块工作
TAXONOMY_KNOWLEDGE = [
    # 动物分类
    "All mammals are animals",
    "All birds are animals",
    "All fish are animals",
    "All reptiles are animals",
    "All insects are animals",

    # 哺乳动物
    "A dog is a mammal",
    "A cat is a mammal",
    "A whale is a mammal",
    "A human is a mammal",
    "An elephant is a mammal",

    # 鸟类
    "A sparrow is a bird",
    "A penguin is a bird",
    "An eagle is a bird",
    "A parrot is a bird",

    # 属性继承
    "All mammals are warm-blooded",
    "All mammals need food",
    "All mammals need water",
    "All animals need food",
    "All animals need water",
    "All birds have feathers",
    "All fish have gills",
    "All mammals breathe air",

    # 能力继承
    "All birds can fly",
    "Penguins cannot fly",
    "All fish can swim",
    "All mammals can move",
]

# 世界模型知识
WORLD_MODEL = [
    # 物体功能
    "A cup can hold water",
    "A knife can cut things",
    "A chair is for sitting",
    "A bed is for sleeping",
    "A book contains information",

    # 物理规律
    "Objects fall when dropped",
    "Water flows downward",
    "Hot air rises",
    "Ice floats on water",

    # 生命周期
    "Seeds grow into plants",
    "Plants produce flowers",
    "Flowers become fruits",

    # 动物身体部位
    "A dog has four legs",
    "A cat has four legs",
    "A bird has two legs",
    "A spider has eight legs",
    "A human has two legs",
    "A fish has no legs",

    # 大小比较
    "An elephant is big",
    "A cat is small",
    "A whale is big",
    "A mouse is small",
    "An elephant is bigger than a cat",
    "A whale is bigger than a fish",

    # 空间关系
    "The sun is above the earth",
    "The sky is above the ground",
    "Roots are below the ground",
    "Fish swim below the surface",

    # 颜色
    "The sky is blue",
    "Grass is green",
    "Snow is white",
    "Coal is black",
    "The sun is yellow",
    "Blood is red",
]

# 常识推理知识
COMMONSENSE_REASONING = [
    # 人类需求
    "Hungry people want to eat",
    "Tired people want to sleep",
    "Thirsty people want to drink",

    # 天气常识
    "Rain makes things wet",
    "Umbrellas protect from rain",
    "Winter is cold",
    "Summer is hot",

    # 日常常识
    "Night is dark",
    "Day is bright",
    "Fire is dangerous",

    # 元知识
    "Facts can be verified",
    "Opinions are subjective",
    "Evidence supports conclusions",
]

# 中文基础知识
CHINESE_KNOWLEDGE = [
    # 数学
    "一加一等于二",
    "二加二等于四",
    "三乘三等于九",
    "十减五等于五",

    # 时间
    "一天有二十四小时",
    "一周有七天",
    "一年有十二个月",
    "一年有三百六十五天",
    "一小时有六十分钟",

    # 自然
    "太阳是太阳系中心的恒星",
    "太阳从东方升起",
    "太阳从西方落下",
    "水在零度结冰",
    "水在一百度沸腾",
    "地球绕太阳转",
    "月亮绕地球转",
    "月亮本身不发光，反射太阳光",
    "植物需要阳光、水和空气才能生长",
]

# 地理知识
GEOGRAPHY_KNOWLEDGE = [
    "中国的首都是北京",
    "美国的首都是华盛顿",
    "日本的首都是东京",
    "法国的首都是巴黎",
    "英国的首都是伦敦",
    "Beijing is the capital of China",
    "Washington is the capital of the United States",
    "Tokyo is the capital of Japan",
    "地球有七大洲",
    "地球有四大洋",
    "长江是中国最长的河流",
    "珠穆朗玛峰是世界最高峰",
    "北京是中国的首都，人口约两千万",
    "上海是中国最大的城市",
    "地球绕太阳转一圈需要一年",
    "太阳系有八大行星",
]

# 生活常识
LIFE_KNOWLEDGE = [
    "早餐是一天中重要的一餐",
    "人每天需要喝水",
    "睡眠对健康很重要",
    "运动有益身体健康",
    "蔬菜和水果富含维生素",
]

# 科技知识
TECH_KNOWLEDGE = [
    "计算机由硬件和软件组成",
    "互联网连接全球的计算机",
    "人工智能是计算机科学的分支",
    "手机是移动通信设备",
    "电脑需要电力才能工作",
    "软件是程序的集合",
]

# 动物知识
ANIMAL_KNOWLEDGE = [
    "狗是人类的朋友",
    "猫喜欢吃鱼",
    "鸟有翅膀",
    "鱼用鳃呼吸",
    "蜜蜂会采蜜",
    "蝴蝶由毛毛虫变成",
    "大象是陆地上最大的动物",
    "鲸鱼是海洋中最大的动物",
]

# 食物知识
FOOD_KNOWLEDGE = [
    "苹果是水果",
    "香蕉是水果",
    "西红柿是蔬菜",
    "米饭是主食",
    "牛奶含有蛋白质",
]

CAUSAL_PAIRS = [
    ("fire", "heat", 0.95),
    ("rain", "wet ground", 0.9),
    ("study", "knowledge", 0.85),
    ("exercise", "health", 0.8),
    ("eating", "energy", 0.9),
    ("sleeping", "rest", 0.9),
    ("practice", "skill", 0.85),
    ("cold", "ice", 0.8),
    ("heat", "evaporation", 0.85),
    ("heat", "ice melting", 0.9),
    ("温度升高", "冰融化", 0.9),
    ("加热", "冰融化", 0.9),
]

# 类比关系
ANALOGIES = [
    ("hot", "cold", "big", "small"),
    ("up", "down", "left", "right"),
    ("day", "night", "light", "dark"),
    ("fast", "slow", "quick", "sluggish"),
    ("begin", "end", "start", "finish"),
]

# 知识图谱三元组
KG_TRIPLES = [
    ("water", "state_at_0C", "ice"),
    ("water", "state_at_100C", "steam"),
    ("sun", "provides", "light"),
    ("sun", "provides", "heat"),
    ("earth", "has", "gravity"),
    ("triangle", "has_sides", "three"),
    ("square", "has_sides", "four"),
]

def get_all_knowledge():
    """获取所有基础知识"""
    all_knowledge = []
    all_knowledge.extend(MATH_KNOWLEDGE)
    all_knowledge.extend(PHYSICS_KNOWLEDGE)
    all_knowledge.extend(LOGIC_KNOWLEDGE)
    all_knowledge.extend(LANGUAGE_KNOWLEDGE)
    all_knowledge.extend(COMMON_SENSE)
    all_knowledge.extend(TAXONOMY_KNOWLEDGE)
    all_knowledge.extend(WORLD_MODEL)
    all_knowledge.extend(COMMONSENSE_REASONING)
    all_knowledge.extend(CHINESE_KNOWLEDGE)
    all_knowledge.extend(GEOGRAPHY_KNOWLEDGE)
    all_knowledge.extend(LIFE_KNOWLEDGE)
    all_knowledge.extend(TECH_KNOWLEDGE)
    all_knowledge.extend(ANIMAL_KNOWLEDGE)
    all_knowledge.extend(FOOD_KNOWLEDGE)
    return all_knowledge

def get_causal_pairs():
    """获取因果关系对"""
    return CAUSAL_PAIRS

def get_analogies():
    """获取类比关系"""
    return ANALOGIES

def get_kg_triples():
    """获取知识图谱三元组"""
    return KG_TRIPLES
