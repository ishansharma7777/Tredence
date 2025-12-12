"""
FastAPI application with workflow engine endpoints.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any
import uuid
from .models import (
    GraphCreateRequest, GraphRunRequest, GraphRunResponse,
    GraphStateResponse, GraphDefinition
)
from .graph_engine import graph_engine
from .workflows import code_review  # Import to register tools

app = FastAPI(
    title="Workflow Engine API",
    description="A minimal workflow/graph engine for executing agent workflows",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/graph/create", response_model=Dict[str, str])
async def create_graph(request: GraphCreateRequest) -> Dict[str, str]:
    """
    Create a new graph definition.
    
    Example request body:
    {
        "name": "code_review",
        "definition": {
            "nodes": [
                {"id": "extract", "name": "Extract Functions", "function_name": "extract_functions"},
                {"id": "complexity", "name": "Check Complexity", "function_name": "check_complexity"},
                {"id": "detect", "name": "Detect Issues", "function_name": "detect_issues"},
                {"id": "suggest", "name": "Suggest Improvements", "function_name": "suggest_improvements"},
                {"id": "quality", "name": "Calculate Quality", "function_name": "calculate_quality_score"}
            ],
            "edges": [
                {"from_node": "extract", "to_node": "complexity"},
                {"from_node": "complexity", "to_node": "detect"},
                {"from_node": "detect", "to_node": "suggest"},
                {"from_node": "suggest", "to_node": "quality"}
            ],
            "entry_node": "extract"
        }
    }
    """
    try:
        graph_id = str(uuid.uuid4())
        graph_engine.create_graph(graph_id, request.definition)
        return {"graph_id": graph_id, "name": request.name}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/graph/run", response_model=GraphRunResponse)
async def run_graph(request: GraphRunRequest) -> GraphRunResponse:
    """
    Run a graph workflow with initial state.
    
    Example request body:
    {
        "graph_id": "your-graph-id",
        "initial_state": {
            "code": "def hello():\n    print('Hello')\n    return True"
        }
    }
    """
    try:
        response = graph_engine.run_graph(request.graph_id, request.initial_state)
        return response
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/graph/state/{run_id}", response_model=GraphStateResponse)
async def get_graph_state(run_id: str) -> GraphStateResponse:
    """
    Get the current state of a workflow run.
    """
    workflow_state = graph_engine.get_run_state(run_id)
    if not workflow_state:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found")
    
    return GraphStateResponse(
        run_id=workflow_state.run_id,
        current_state=workflow_state.state.copy(),
        current_node=workflow_state.current_node,
        execution_log=workflow_state.execution_log.copy(),
        status=workflow_state.status
    )


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Workflow Engine API",
        "version": "1.0.0",
        "endpoints": {
            "POST /graph/create": "Create a new graph definition",
            "POST /graph/run": "Run a graph workflow",
            "GET /graph/state/{run_id}": "Get workflow run state",
            "GET /tools": "List available tools"
        }
    }


@app.get("/tools")
async def list_tools():
    """List all available tools."""
    from .tool_registry import tool_registry
    return {
        "tools": tool_registry.list_tools(),
        "count": len(tool_registry.list_tools())
    }

