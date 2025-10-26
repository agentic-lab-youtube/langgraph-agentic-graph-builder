from fastapi import APIRouter
from pydantic import Field, BaseModel
from vizualization_graph.graph_workflow import final_graph
import uuid
import base64

graph_agent_router = APIRouter()

class GraphRequest(BaseModel):
    graph_input: str = Field(..., description="Input or description for generating the graph")
    graph_type: str = Field(..., description="type of graph to generate")
    session_id: str

@graph_agent_router.post("/generate-agent-diagram")
async def generate_graph(payload: GraphRequest):
    graph_input = payload.graph_input
    graph_type = payload.graph_type
    
    if payload.session_id:
        thread_id = payload.session_id
        print(f"Continuing conversation with thread_id: {thread_id}")
    else:
        thread_id = str(uuid.uuid4())
        print(f"Starting new conversation with thread_id: {thread_id}")

    config = {"configurable": {"thread_id": thread_id}}
    inputs = {"graph_input": graph_input, "graph_type": graph_type}

    final_state = final_graph.invoke(inputs, config)
    
    graph_code = final_state.get("graph_code")
    graph_type = final_state.get("graph_type")
    reflection = final_state.get("reflect", {})
    
    # Prepare a clean JSON response
    response_data = {
        "session_id": thread_id,
        "graph_code": graph_code,
        "critique": reflection.get("critique"),
        "is_valid": reflection.get("is_valid"),
        "graph_type": graph_type
    }
    
    return response_data
