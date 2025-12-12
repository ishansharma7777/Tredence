"""
Data models for the workflow engine.
"""
from typing import Any, Dict, List, Optional, Callable
from pydantic import BaseModel, Field
from enum import Enum


class NodeType(str, Enum):
    """Types of nodes in the workflow."""
    STANDARD = "standard"
    CONDITIONAL = "conditional"
    LOOP = "loop"


class Node(BaseModel):
    """Represents a node in the workflow graph."""
    id: str
    name: str
    function_name: str  # Name of the function to execute
    node_type: NodeType = NodeType.STANDARD
    condition: Optional[str] = None  # For conditional nodes: state key to check
    condition_value: Optional[Any] = None  # Value to compare against
    condition_operator: Optional[str] = None  # ">", "<", ">=", "<=", "==", "!="
    loop_condition: Optional[str] = None  # For loop nodes: condition to check
    loop_max_iterations: Optional[int] = None  # Maximum iterations for safety


class Edge(BaseModel):
    """Represents an edge (connection) between nodes."""
    from_node: str
    to_node: str
    condition: Optional[str] = None  # Optional condition for branching


class GraphDefinition(BaseModel):
    """Complete graph definition."""
    nodes: List[Node]
    edges: List[Edge]
    entry_node: str  # Starting node ID


class GraphCreateRequest(BaseModel):
    """Request to create a new graph."""
    name: str
    definition: GraphDefinition


class GraphRunRequest(BaseModel):
    """Request to run a graph."""
    graph_id: str
    initial_state: Dict[str, Any] = Field(default_factory=dict)


class ExecutionLog(BaseModel):
    """Log entry for workflow execution."""
    node_id: str
    node_name: str
    timestamp: str
    state_snapshot: Dict[str, Any]
    status: str  # "success", "error", "skipped"
    error_message: Optional[str] = None
    iteration: Optional[int] = None  # For loop nodes


class GraphRunResponse(BaseModel):
    """Response from running a graph."""
    run_id: str
    final_state: Dict[str, Any]
    execution_log: List[ExecutionLog]
    status: str  # "completed", "failed", "running"


class GraphStateResponse(BaseModel):
    """Response for getting graph state."""
    run_id: str
    current_state: Dict[str, Any]
    current_node: Optional[str]
    execution_log: List[ExecutionLog]
    status: str

