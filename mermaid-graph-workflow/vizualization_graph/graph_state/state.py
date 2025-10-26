from typing import List, TypedDict
from ..graph_schema.common_schema import Reflection

class GraphState(TypedDict):
    """
    Represents the state of our graph.
    """
    graph_input: str
    graph_type: str
    graph_code: str
    reflect: Reflection
