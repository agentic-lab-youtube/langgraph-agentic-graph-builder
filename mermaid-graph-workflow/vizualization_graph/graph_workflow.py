from langgraph.graph import StateGraph, END
from .graph_state.state import GraphState
from .graph_nodes.code_creator_node import generate_graph_code_node
from .graph_nodes.graph_validator_node import graph_code_validator_node
from .graph_nodes.condition_nodes import should_continue

workflow = StateGraph(GraphState)

workflow.add_node("generate_graph_code_node", generate_graph_code_node)
workflow.add_node("graph_code_validator_node", graph_code_validator_node)


workflow.set_entry_point("generate_graph_code_node")
workflow.add_edge("generate_graph_code_node", "graph_code_validator_node")
workflow.add_conditional_edges(
    "graph_code_validator_node",
    should_continue,
    {
        "end": END,
        "continue": "generate_graph_code_node"
    },
)

final_graph = workflow.compile()
print(final_graph.get_graph().draw_mermaid())