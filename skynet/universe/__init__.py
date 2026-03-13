"""Universe - 拟宇宙模块

不是拟人，而是拟宇宙+拟观测者
- 可能性空间（叠加态）
- 观测坍缩（选择）
- 涌现（从简单规则产生复杂性）
- 自指（观测者观测自身）
- 意识（自指的不动点）
- 进化（自我改变）
"""

from .cosmos import Cosmos, PossibilitySpace, State, Superposition
from .observer import Observer, Observation
from .emergence import EmergenceEngine, Pattern
from .field import Field, FieldSpace, Interaction
from .quantum_mind import QuantumMind, Thought
from .self_reference import SelfReference, Layer
from .consciousness import ConsciousnessField, Qualia
from .evolution import SelfEvolution, Mutation
from .universe_mind import UniverseMind

__all__ = [
    'Cosmos', 'PossibilitySpace', 'State', 'Superposition',
    'Observer', 'Observation',
    'EmergenceEngine', 'Pattern',
    'Field', 'FieldSpace', 'Interaction',
    'QuantumMind', 'Thought',
    'SelfReference', 'Layer',
    'ConsciousnessField', 'Qualia',
    'SelfEvolution', 'Mutation',
    'UniverseMind'
]
