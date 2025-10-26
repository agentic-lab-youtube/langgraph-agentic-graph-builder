from ..graph_state.state import GraphState


def should_continue(state: GraphState) -> str:
    """
    Conditional edge logic. Determines if we should continue revising or end.
    """
    print("SHOULD CONTINUE")
    
    verification = state.get("reflect", {})
    is_valid = verification.get("is_valid", False)
    critique = verification.get("critique", "")
    graph_type = state.get("graph_type")
    graph_code = state.get("graph_code", "")

    print(f"--- Checking Condition ---")
    print(f"Graph Type: {graph_type}")
    print(f"Is Valid: {is_valid}")
    print(f"Critique: {critique}")
    print(f"Graph Code Present: {bool(graph_code)}")

    # Check if we have valid code
    if not graph_code:
        print("CONTINUE: No diagram code generated yet.")
        return "continue"
    
    # Check validation status
    if is_valid is True:
        print("END: Mermaid diagram code is valid.")
        return "end"
    elif is_valid is False:
        print("CONTINUE: Diagram validation failed, needs revision.")
        return "continue"
    else:
        # is_valid is None or not set - treat as invalid
        print("CONTINUE: Validation status unclear, regenerating.")
        return "continue"
