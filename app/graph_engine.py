"""
Core Graph Engine - handles workflow execution, state management, branching, and looping.
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
from .models import (
    GraphDefinition, Node, Edge, ExecutionLog, GraphRunResponse, NodeType
)
from .tool_registry import tool_registry


class WorkflowState:
    """Manages the state of a workflow execution."""
    
    def __init__(self, initial_state: Dict[str, Any]):
        self.state: Dict[str, Any] = initial_state.copy()
        self.execution_log: List[ExecutionLog] = []
        self.current_node: Optional[str] = None
        self.status: str = "running"
        self.run_id: str = str(uuid.uuid4())
        self._loop_iterations: Dict[str, int] = {}  # Track iterations per loop node
    
    def update(self, updates: Dict[str, Any]) -> None:
        """Update the state with new values."""
        self.state.update(updates)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a value from the state."""
        return self.state.get(key, default)
    
    def add_log(self, log: ExecutionLog) -> None:
        """Add an execution log entry."""
        self.execution_log.append(log)
    
    def increment_loop_iteration(self, node_id: str) -> int:
        """Increment and return loop iteration count for a node."""
        if node_id not in self._loop_iterations:
            self._loop_iterations[node_id] = 0
        self._loop_iterations[node_id] += 1
        return self._loop_iterations[node_id]
    
    def get_loop_iteration(self, node_id: str) -> int:
        """Get current loop iteration count for a node."""
        return self._loop_iterations.get(node_id, 0)


class GraphEngine:
    """Core engine for executing workflow graphs."""
    
    def __init__(self):
        self.graphs: Dict[str, GraphDefinition] = {}
        self.runs: Dict[str, WorkflowState] = {}
    
    def create_graph(self, graph_id: str, definition: GraphDefinition) -> None:
        """Register a new graph definition."""
        # Validate graph
        self._validate_graph(definition)
        self.graphs[graph_id] = definition
    
    def _validate_graph(self, definition: GraphDefinition) -> None:
        """Validate graph definition."""
        node_ids = {node.id for node in definition.nodes}
        
        # Check entry node exists
        if definition.entry_node not in node_ids:
            raise ValueError(f"Entry node '{definition.entry_node}' not found in nodes")
        
        # Check edges reference valid nodes
        for edge in definition.edges:
            if edge.from_node not in node_ids:
                raise ValueError(f"Edge from_node '{edge.from_node}' not found")
            if edge.to_node not in node_ids:
                raise ValueError(f"Edge to_node '{edge.to_node}' not found")
    
    def run_graph(self, graph_id: str, initial_state: Dict[str, Any]) -> GraphRunResponse:
        """Execute a graph workflow."""
        if graph_id not in self.graphs:
            raise ValueError(f"Graph '{graph_id}' not found")
        
        graph = self.graphs[graph_id]
        workflow_state = WorkflowState(initial_state)
        self.runs[workflow_state.run_id] = workflow_state
        
        try:
            self._execute_node(graph, graph.entry_node, workflow_state)
            workflow_state.status = "completed"
        except Exception as e:
            workflow_state.status = "failed"
            # Add error log
            workflow_state.add_log(ExecutionLog(
                node_id=workflow_state.current_node or "unknown",
                node_name="Error",
                timestamp=datetime.now().isoformat(),
                state_snapshot=workflow_state.state.copy(),
                status="error",
                error_message=str(e)
            ))
        
        return GraphRunResponse(
            run_id=workflow_state.run_id,
            final_state=workflow_state.state.copy(),
            execution_log=workflow_state.execution_log.copy(),
            status=workflow_state.status
        )
    
    def _execute_node(self, graph: GraphDefinition, node_id: str, state: WorkflowState) -> None:
        """Execute a single node."""
        node = next((n for n in graph.nodes if n.id == node_id), None)
        if not node:
            raise ValueError(f"Node '{node_id}' not found")
        
        state.current_node = node_id
        
        # Handle loop nodes
        if node.node_type == NodeType.LOOP:
            self._execute_loop_node(graph, node, state)
        else:
            # Execute standard or conditional node
            self._execute_single_node(graph, node, state)
    
    def _execute_single_node(self, graph: GraphDefinition, node: Node, state: WorkflowState) -> None:
        """Execute a single node (non-loop)."""
        try:
            # Get the tool function
            tool_func = tool_registry.get(node.function_name)
            
            # Execute the function with current state
            result = tool_func(state.state.copy())
            
            # Update state with result
            if isinstance(result, dict):
                state.update(result)
            
            # Create execution log
            log = ExecutionLog(
                node_id=node.id,
                node_name=node.name,
                timestamp=datetime.now().isoformat(),
                state_snapshot=state.state.copy(),
                status="success"
            )
            state.add_log(log)
            
            # Determine next node
            next_node = self._get_next_node(graph, node, state)
            if next_node:
                self._execute_node(graph, next_node, state)
        
        except Exception as e:
            log = ExecutionLog(
                node_id=node.id,
                node_name=node.name,
                timestamp=datetime.now().isoformat(),
                state_snapshot=state.state.copy(),
                status="error",
                error_message=str(e)
            )
            state.add_log(log)
            raise
    
    def _execute_loop_node(self, graph: GraphDefinition, node: Node, state: WorkflowState) -> None:
        """Execute a loop node."""
        iteration = state.increment_loop_iteration(node.id)
        
        # Check max iterations
        if node.loop_max_iterations and iteration > node.loop_max_iterations:
            log = ExecutionLog(
                node_id=node.id,
                node_name=node.name,
                timestamp=datetime.now().isoformat(),
                state_snapshot=state.state.copy(),
                status="skipped",
                error_message=f"Max iterations ({node.loop_max_iterations}) reached",
                iteration=iteration
            )
            state.add_log(log)
            # Exit loop, go to next node
            next_node = self._get_next_node(graph, node, state)
            if next_node:
                self._execute_node(graph, next_node, state)
            return
        
        # Execute the loop body
        try:
            tool_func = tool_registry.get(node.function_name)
            result = tool_func(state.state.copy())
            
            if isinstance(result, dict):
                state.update(result)
            
            log = ExecutionLog(
                node_id=node.id,
                node_name=node.name,
                timestamp=datetime.now().isoformat(),
                state_snapshot=state.state.copy(),
                status="success",
                iteration=iteration
            )
            state.add_log(log)
            
            # Check loop condition
            should_continue = self._evaluate_condition(
                node.loop_condition, state.state
            )
            
            if should_continue:
                # Continue loop
                self._execute_loop_node(graph, node, state)
            else:
                # Exit loop, go to next node
                next_node = self._get_next_node(graph, node, state)
                if next_node:
                    self._execute_node(graph, next_node, state)
        
        except Exception as e:
            log = ExecutionLog(
                node_id=node.id,
                node_name=node.name,
                timestamp=datetime.now().isoformat(),
                state_snapshot=state.state.copy(),
                status="error",
                error_message=str(e),
                iteration=iteration
            )
            state.add_log(log)
            raise
    
    def _get_next_node(self, graph: GraphDefinition, current_node: Node, state: WorkflowState) -> Optional[str]:
        """Determine the next node to execute based on edges and conditions."""
        # Find edges from current node
        outgoing_edges = [e for e in graph.edges if e.from_node == current_node.id]
        
        if not outgoing_edges:
            return None  # End of workflow
        
        # If only one edge, follow it
        if len(outgoing_edges) == 1:
            edge = outgoing_edges[0]
            # Check edge condition if present
            if edge.condition:
                if self._evaluate_condition(edge.condition, state.state):
                    return edge.to_node
                else:
                    return None
            return edge.to_node
        
        # Multiple edges - check conditions
        for edge in outgoing_edges:
            if edge.condition:
                if self._evaluate_condition(edge.condition, state.state):
                    return edge.to_node
            else:
                # Default to first unconditional edge
                return edge.to_node
        
        # If no conditions matched, return first edge
        return outgoing_edges[0].to_node if outgoing_edges else None
    
    def _evaluate_condition(self, condition: str, state: Dict[str, Any]) -> bool:
        """Evaluate a condition string against the state."""
        if not condition:
            return True
        
        try:
            # Simple condition evaluation
            # Format: "key operator value" or "key" (truthy check)
            parts = condition.strip().split()
            
            if len(parts) == 1:
                # Simple truthy check
                key = parts[0]
                value = state.get(key)
                return bool(value)
            
            if len(parts) == 3:
                key, operator, value_str = parts
                state_value = state.get(key)
                
                # Try to convert value_str to appropriate type
                try:
                    if isinstance(state_value, (int, float)):
                        value = float(value_str)
                    elif isinstance(state_value, bool):
                        value = value_str.lower() in ('true', '1', 'yes')
                    else:
                        value = value_str
                except:
                    value = value_str
                
                # Evaluate operator
                if operator == ">":
                    return state_value > value
                elif operator == "<":
                    return state_value < value
                elif operator == ">=":
                    return state_value >= value
                elif operator == "<=":
                    return state_value <= value
                elif operator == "==":
                    return state_value == value
                elif operator == "!=":
                    return state_value != value
                else:
                    return False
            
            return False
        
        except Exception as e:
            # If condition evaluation fails, return False
            return False
    
    def get_run_state(self, run_id: str) -> Optional[WorkflowState]:
        """Get the state of a workflow run."""
        return self.runs.get(run_id)


# Global graph engine instance
graph_engine = GraphEngine()

