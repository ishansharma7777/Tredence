# Complete Application Architecture & Workflow Explanation

This document provides a comprehensive explanation of the Workflow Engine application: what it does, how it works, and how all components interact.

---

## Table of Contents

1. [Overview: What is This Application?](#overview)
2. [High-Level Architecture](#high-level-architecture)
3. [Component Breakdown](#component-breakdown)
4. [Complete Workflow: From Request to Response](#complete-workflow)
5. [Data Flow Diagram](#data-flow-diagram)
6. [Detailed Component Explanations](#detailed-component-explanations)
7. [Example: Code Review Workflow Walkthrough](#example-walkthrough)
8. [Key Concepts Explained](#key-concepts)
9. [How to Explain This Code](#how-to-explain)

---

## Overview: What is This Application?

### Purpose
This is a **Workflow Engine** - a system that allows you to:
- Define workflows as graphs (nodes connected by edges)
- Execute workflows step-by-step
- Manage state that flows through the workflow
- Support branching (conditional paths)
- Support looping (repeat steps until conditions are met)

### Real-World Analogy
Think of it like a **factory assembly line**:
- **Nodes** = Workstations (each does a specific task)
- **Edges** = Conveyor belts (move work between stations)
- **State** = The product being assembled (gets modified at each station)
- **Graph** = The blueprint of the entire assembly line
- **Tools** = The machines/workers at each workstation

### What Problem Does It Solve?
Instead of writing linear code, you can:
- Create reusable workflow templates
- Visualize complex processes as graphs
- Easily modify workflows without changing code
- Track execution step-by-step
- Support dynamic decision-making (branching/looping)

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Application                       │
│                    (app/main.py)                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │ POST /graph/ │  │ POST /graph/ │  │ GET /graph/   │    │
│  │ create       │  │ run          │  │ state/{id}    │    │
│  └──────┬───────┘  └──────┬───────┘  └──────┬────────┘    │
└─────────┼──────────────────┼─────────────────┼─────────────┘
          │                  │                 │
          ▼                  ▼                 ▼
┌─────────────────────────────────────────────────────────────┐
│              Graph Engine (app/graph_engine.py)              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  • Stores graph definitions                          │  │
│  │  • Executes workflows                                │  │
│  │  • Manages state                                     │  │
│  │  • Handles branching & looping                       │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────┬──────────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────────┐
│          Tool Registry (app/tool_registry.py)               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  • Stores registered functions                        │  │
│  │  • Maps function names to callable functions          │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────┬──────────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────────┐
│      Workflow Tools (app/workflows/code_review.py)          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  • extract_functions                                 │  │
│  │  • check_complexity                                  │  │
│  │  • detect_issues                                     │  │
│  │  • suggest_improvements                              │  │
│  │  • calculate_quality_score                           │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## Component Breakdown

### 1. **FastAPI Application** (`app/main.py`)
**Role:** HTTP API server that exposes endpoints

**What it does:**
- Receives HTTP requests
- Validates input using Pydantic models
- Calls the Graph Engine
- Returns JSON responses
- Handles CORS (Cross-Origin Resource Sharing)

**Key Endpoints:**
- `POST /graph/create` - Register a new workflow graph
- `POST /graph/run` - Execute a workflow
- `GET /graph/state/{run_id}` - Get execution status
- `GET /tools` - List available tools

### 2. **Graph Engine** (`app/graph_engine.py`)
**Role:** Core execution engine

**What it does:**
- Stores graph definitions in memory
- Executes workflows node by node
- Manages workflow state
- Handles branching (conditional routing)
- Handles looping (repeat until condition)
- Tracks execution logs

**Key Classes:**
- `GraphEngine` - Main engine class
- `WorkflowState` - Manages state for a single execution

### 3. **Tool Registry** (`app/tool_registry.py`)
**Role:** Central registry for all executable functions

**What it does:**
- Stores functions that can be called by nodes
- Maps function names (strings) to actual Python functions
- Provides decorator `@register_tool` for easy registration

**Why it exists:**
- Decouples graph definitions from code
- Allows dynamic function lookup by name
- Makes it easy to add new tools

### 4. **Models** (`app/models.py`)
**Role:** Data structures and validation

**What it does:**
- Defines Pydantic models for type safety
- Validates incoming data
- Provides structure for requests/responses

**Key Models:**
- `Node` - Represents a workflow step
- `Edge` - Represents connection between nodes
- `GraphDefinition` - Complete workflow definition
- `ExecutionLog` - Log entry for each step

### 5. **Workflow Tools** (`app/workflows/code_review.py`)
**Role:** Actual business logic functions

**What it does:**
- Contains functions that do actual work
- Each function is registered as a tool
- Functions read from state and return updates

**Example Tools:**
- `extract_functions` - Parses code to find functions
- `check_complexity` - Calculates code complexity
- `detect_issues` - Finds code problems
- `suggest_improvements` - Generates suggestions
- `calculate_quality_score` - Computes quality metric

---

## Complete Workflow: From Request to Response

### Scenario: User wants to run a code review workflow

### Step 1: Create Graph (POST /graph/create)

```
User Request
    │
    ▼
FastAPI receives POST /graph/create
    │
    ▼
Validates request body using GraphCreateRequest model
    │
    ▼
Calls graph_engine.create_graph(graph_id, definition)
    │
    ▼
GraphEngine validates:
    • Entry node exists
    • All edges reference valid nodes
    • Graph structure is valid
    │
    ▼
Stores graph definition in memory: self.graphs[graph_id] = definition
    │
    ▼
Returns {graph_id: "...", name: "..."}
    │
    ▼
FastAPI sends JSON response to user
```

**What happens:**
1. User sends JSON with graph definition
2. FastAPI validates it matches `GraphCreateRequest` schema
3. Graph Engine validates the graph structure
4. Graph is stored with a unique ID
5. User receives the graph ID (needed to run it later)

### Step 2: Run Graph (POST /graph/run)

```
User Request with graph_id and initial_state
    │
    ▼
FastAPI receives POST /graph/run
    │
    ▼
Validates request using GraphRunRequest model
    │
    ▼
Calls graph_engine.run_graph(graph_id, initial_state)
    │
    ▼
GraphEngine:
    1. Looks up graph definition
    2. Creates WorkflowState with initial_state
    3. Stores state in self.runs[run_id]
    4. Starts execution at entry_node
    │
    ▼
_execute_node() is called recursively:
    │
    ├─► Get node definition
    ├─► Check node type (standard/loop/conditional)
    ├─► Get tool function from registry
    ├─► Execute tool function with current state
    ├─► Update state with function result
    ├─► Log execution
    ├─► Determine next node (_get_next_node)
    └─► Recursively call _execute_node for next node
    │
    ▼
When no more nodes:
    │
    ▼
Set workflow_state.status = "completed"
    │
    ▼
Return GraphRunResponse with:
    • run_id
    • final_state
    • execution_log
    • status
    │
    ▼
FastAPI sends JSON response to user
```

**Detailed Execution Flow:**

#### 2.1: Initial Setup
```python
# In graph_engine.run_graph()
graph = self.graphs[graph_id]  # Get graph definition
workflow_state = WorkflowState(initial_state)  # Create state
self.runs[workflow_state.run_id] = workflow_state  # Store for later
self._execute_node(graph, graph.entry_node, workflow_state)  # Start!
```

#### 2.2: Execute Node
```python
# In _execute_node()
node = find_node_by_id(node_id)  # Get node definition
state.current_node = node_id  # Track current position

if node.node_type == NodeType.LOOP:
    _execute_loop_node(...)  # Handle looping
else:
    _execute_single_node(...)  # Handle normal execution
```

#### 2.3: Execute Single Node
```python
# In _execute_single_node()
tool_func = tool_registry.get(node.function_name)  # Get function
result = tool_func(state.state.copy())  # Execute function
state.update(result)  # Merge result into state
log_execution(...)  # Record what happened
next_node = _get_next_node(...)  # Find next step
if next_node:
    _execute_node(graph, next_node, state)  # Continue!
```

#### 2.4: Determine Next Node
```python
# In _get_next_node()
outgoing_edges = find_edges_from(current_node)

if len(outgoing_edges) == 1:
    # Single path - follow it
    if edge.condition:
        if evaluate_condition(edge.condition, state):
            return edge.to_node
    else:
        return edge.to_node

# Multiple edges - check conditions
for edge in outgoing_edges:
    if edge.condition:
        if evaluate_condition(edge.condition, state):
            return edge.to_node  # First matching condition
```

#### 2.5: Handle Looping
```python
# In _execute_loop_node()
iteration = state.increment_loop_iteration(node.id)

if iteration > max_iterations:
    exit_loop()  # Safety: prevent infinite loops
    return

# Execute loop body
tool_func = tool_registry.get(node.function_name)
result = tool_func(state.state.copy())
state.update(result)

# Check loop condition
should_continue = evaluate_condition(node.loop_condition, state)

if should_continue:
    _execute_loop_node(...)  # Loop again!
else:
    proceed_to_next_node()  # Exit loop
```

### Step 3: Get State (GET /graph/state/{run_id})

```
User Request with run_id
    │
    ▼
FastAPI receives GET /graph/state/{run_id}
    │
    ▼
Calls graph_engine.get_run_state(run_id)
    │
    ▼
GraphEngine looks up: self.runs[run_id]
    │
    ▼
Returns WorkflowState object
    │
    ▼
FastAPI converts to GraphStateResponse
    │
    ▼
Sends JSON response with:
    • current_state
    • current_node
    • execution_log
    • status
```

---

## Data Flow Diagram

### State Evolution Through Workflow

```
Initial State:
{
  "code": "def hello():\n    return True"
}
    │
    ▼ [extract_functions]
{
  "code": "def hello():\n    return True",
  "functions": [
    {"name": "hello", "start_line": 1, ...}
  ],
  "function_count": 1
}
    │
    ▼ [check_complexity]
{
  "code": "...",
  "functions": [...],
  "function_count": 1,
  "complexity_scores": [
    {"function_name": "hello", "complexity": 5, ...}
  ],
  "average_complexity": 5.0
}
    │
    ▼ [detect_issues]
{
  "code": "...",
  "functions": [...],
  "complexity_scores": [...],
  "issues": [
    {"type": "print_statement", "line": 3, ...}
  ],
  "issue_count": 1
}
    │
    ▼ [suggest_improvements]
{
  "code": "...",
  "issues": [...],
  "issue_count": 1,
  "suggestions": [
    {"type": "improvement", "message": "..."}
  ],
  "suggestion_count": 1
}
    │
    ▼ [calculate_quality_score]
{
  "code": "...",
  "issues": [...],
  "suggestions": [...],
  "quality_score": 85.5
}
```

**Key Point:** Each tool function:
1. Reads from state (using `state.get()`)
2. Performs computation
3. Returns updates (dictionary)
4. Updates are merged into state (using `state.update()`)

---

## Detailed Component Explanations

### 1. FastAPI Application (`app/main.py`)

#### Purpose
Provides HTTP API endpoints for interacting with the workflow engine.

#### Key Code Sections

**CORS Middleware:**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```
**What it does:** Allows web browsers to make requests from different domains (important for web apps).

**Create Graph Endpoint:**
```python
@app.post("/graph/create", response_model=Dict[str, str])
async def create_graph(request: GraphCreateRequest) -> Dict[str, str]:
    graph_id = str(uuid.uuid4())  # Generate unique ID
    graph_engine.create_graph(graph_id, request.definition)  # Store graph
    return {"graph_id": graph_id, "name": request.name}
```
**What it does:**
- Receives graph definition from user
- Generates unique ID
- Stores graph in engine
- Returns ID for later use

**Run Graph Endpoint:**
```python
@app.post("/graph/run", response_model=GraphRunResponse)
async def run_graph(request: GraphRunRequest) -> GraphRunResponse:
    response = graph_engine.run_graph(request.graph_id, request.initial_state)
    return response
```
**What it does:**
- Receives graph_id and initial state
- Executes workflow
- Returns execution results

**Get State Endpoint:**
```python
@app.get("/graph/state/{run_id}", response_model=GraphStateResponse)
async def get_graph_state(run_id: str) -> GraphStateResponse:
    workflow_state = graph_engine.get_run_state(run_id)
    if not workflow_state:
        raise HTTPException(status_code=404, detail="Run not found")
    return GraphStateResponse(...)
```
**What it does:**
- Looks up execution by run_id
- Returns current state and execution log

### 2. Graph Engine (`app/graph_engine.py`)

#### Purpose
Core execution engine that runs workflows.

#### Key Classes

**WorkflowState:**
```python
class WorkflowState:
    def __init__(self, initial_state: Dict[str, Any]):
        self.state: Dict[str, Any] = initial_state.copy()
        self.execution_log: List[ExecutionLog] = []
        self.current_node: Optional[str] = None
        self.status: str = "running"
        self.run_id: str = str(uuid.uuid4())
        self._loop_iterations: Dict[str, int] = {}
```
**What it stores:**
- `state` - Current workflow state (shared data)
- `execution_log` - History of all executed nodes
- `current_node` - Which node is currently executing
- `status` - "running", "completed", or "failed"
- `run_id` - Unique identifier for this execution
- `_loop_iterations` - Tracks how many times each loop ran

**GraphEngine:**
```python
class GraphEngine:
    def __init__(self):
        self.graphs: Dict[str, GraphDefinition] = {}  # Stored graphs
        self.runs: Dict[str, WorkflowState] = {}  # Active/completed runs
```

**Key Methods:**

**create_graph():**
```python
def create_graph(self, graph_id: str, definition: GraphDefinition) -> None:
    self._validate_graph(definition)  # Check structure
    self.graphs[graph_id] = definition  # Store it
```
**What it does:**
- Validates graph structure
- Stores graph definition for later use

**run_graph():**
```python
def run_graph(self, graph_id: str, initial_state: Dict[str, Any]) -> GraphRunResponse:
    graph = self.graphs[graph_id]  # Get graph
    workflow_state = WorkflowState(initial_state)  # Create state
    self.runs[workflow_state.run_id] = workflow_state  # Store
    self._execute_node(graph, graph.entry_node, workflow_state)  # Start!
    workflow_state.status = "completed"
    return GraphRunResponse(...)
```
**What it does:**
- Looks up graph definition
- Creates workflow state
- Starts execution at entry node
- Returns final results

**execute_node():**
```python
def _execute_node(self, graph: GraphDefinition, node_id: str, state: WorkflowState) -> None:
    node = find_node(node_id)  # Get node definition
    state.current_node = node_id  # Track position
    
    if node.node_type == NodeType.LOOP:
        self._execute_loop_node(graph, node, state)
    else:
        self._execute_single_node(graph, node, state)
```
**What it does:**
- Finds node definition
- Routes to appropriate handler (loop vs normal)
- Updates current node tracking

**execute_single_node():**
```python
def _execute_single_node(self, graph: GraphDefinition, node: Node, state: WorkflowState) -> None:
    tool_func = tool_registry.get(node.function_name)  # Get function
    result = tool_func(state.state.copy())  # Execute
    state.update(result)  # Merge result
    log_execution(...)  # Record
    next_node = self._get_next_node(graph, node, state)  # Find next
    if next_node:
        self._execute_node(graph, next_node, state)  # Continue
```
**What it does:**
- Gets tool function from registry
- Executes function with current state
- Updates state with result
- Logs execution
- Determines next node
- Recursively continues execution

**get_next_node():**
```python
def _get_next_node(self, graph: GraphDefinition, current_node: Node, state: WorkflowState) -> Optional[str]:
    outgoing_edges = find_edges_from(current_node.id)
    
    if len(outgoing_edges) == 1:
        edge = outgoing_edges[0]
        if edge.condition:
            if self._evaluate_condition(edge.condition, state.state):
                return edge.to_node
        else:
            return edge.to_node
    
    # Multiple edges - check conditions
    for edge in outgoing_edges:
        if edge.condition:
            if self._evaluate_condition(edge.condition, state.state):
                return edge.to_node
```
**What it does:**
- Finds all edges leaving current node
- If single edge: follow it (check condition if present)
- If multiple edges: evaluate conditions to choose path
- Returns next node ID or None (end of workflow)

**evaluate_condition():**
```python
def _evaluate_condition(self, condition: str, state: Dict[str, Any]) -> bool:
    # Parse: "quality_score < 70"
    parts = condition.strip().split()
    if len(parts) == 3:
        key, operator, value_str = parts
        state_value = state.get(key)
        value = convert_to_type(value_str, state_value)
        
        if operator == "<":
            return state_value < value
        elif operator == ">":
            return state_value > value
        # ... etc
```
**What it does:**
- Parses condition string (e.g., "quality_score < 70")
- Gets value from state
- Compares using operator
- Returns True/False

**execute_loop_node():**
```python
def _execute_loop_node(self, graph: GraphDefinition, node: Node, state: WorkflowState) -> None:
    iteration = state.increment_loop_iteration(node.id)
    
    if iteration > max_iterations:
        exit_loop()  # Safety check
        return
    
    # Execute loop body
    tool_func = tool_registry.get(node.function_name)
    result = tool_func(state.state.copy())
    state.update(result)
    
    # Check condition
    should_continue = self._evaluate_condition(node.loop_condition, state.state)
    
    if should_continue:
        self._execute_loop_node(...)  # Loop again
    else:
        proceed_to_next_node()  # Exit
```
**What it does:**
- Increments iteration counter
- Checks max iterations (safety)
- Executes loop body function
- Evaluates loop condition
- If true: loop again (recursive call)
- If false: exit and continue to next node

### 3. Tool Registry (`app/tool_registry.py`)

#### Purpose
Central registry that maps function names to actual Python functions.

#### Why It Exists
- **Decoupling:** Graph definitions use string names, not direct function references
- **Dynamic Lookup:** Functions can be registered at runtime
- **Flexibility:** Easy to add/remove tools without changing graph engine

#### Key Code

**ToolRegistry Class:**
```python
class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, Callable] = {}  # name -> function mapping
    
    def register(self, name: str, func: Callable) -> None:
        self._tools[name] = func
    
    def get(self, name: str) -> Callable:
        if name not in self._tools:
            raise ValueError(f"Tool '{name}' not found")
        return self._tools[name]
```

**Decorator:**
```python
def register_tool(name: str):
    def decorator(func: Callable):
        tool_registry.register(name, func)  # Register when function is defined
        return func
    return decorator
```

**Usage:**
```python
@register_tool("extract_functions")
def extract_functions(state: Dict[str, Any]) -> Dict[str, Any]:
    # Function code...
    return {"functions": [...]}
```

**What happens:**
1. When Python imports `code_review.py`, decorator runs
2. Function is registered with name "extract_functions"
3. Later, graph engine can look it up by name: `tool_registry.get("extract_functions")`

### 4. Models (`app/models.py`)

#### Purpose
Define data structures with validation using Pydantic.

#### Key Models

**Node:**
```python
class Node(BaseModel):
    id: str  # Unique identifier
    name: str  # Human-readable name
    function_name: str  # Tool name to execute
    node_type: NodeType = NodeType.STANDARD
    loop_condition: Optional[str] = None  # For loops
    loop_max_iterations: Optional[int] = None
```
**What it represents:** A single step in the workflow.

**Edge:**
```python
class Edge(BaseModel):
    from_node: str  # Source node ID
    to_node: str  # Destination node ID
    condition: Optional[str] = None  # Optional condition
```
**What it represents:** Connection between two nodes.

**GraphDefinition:**
```python
class GraphDefinition(BaseModel):
    nodes: List[Node]
    edges: List[Edge]
    entry_node: str  # Starting point
```
**What it represents:** Complete workflow structure.

**ExecutionLog:**
```python
class ExecutionLog(BaseModel):
    node_id: str
    node_name: str
    timestamp: str
    state_snapshot: Dict[str, Any]  # State at this moment
    status: str  # "success", "error", "skipped"
    error_message: Optional[str] = None
    iteration: Optional[int] = None  # For loops
```
**What it represents:** Record of each step's execution.

### 5. Workflow Tools (`app/workflows/code_review.py`)

#### Purpose
Contains actual business logic functions that do the work.

#### Tool Function Pattern

**Every tool function follows this pattern:**
```python
@register_tool("function_name")
def function_name(state: Dict[str, Any]) -> Dict[str, Any]:
    # 1. Read from state
    value = state.get("key", default_value)
    
    # 2. Perform computation
    result = do_something(value)
    
    # 3. Return updates
    return {
        "new_key": result,
        "updated_key": updated_value
    }
```

#### Example: extract_functions

```python
@register_tool("extract_functions")
def extract_functions(state: Dict[str, Any]) -> Dict[str, Any]:
    code = state.get("code", "")  # Read input
    
    # Parse code to find functions
    functions = []
    lines = code.split("\n")
    current_function = None
    
    for i, line in enumerate(lines):
        if "def " in line:
            # Found function definition
            func_name = line.split("def ")[1].split("(")[0].strip()
            current_function = {
                "name": func_name,
                "start_line": i + 1,
                "lines": []
            }
        elif current_function:
            current_function["lines"].append(line)
    
    # Return updates to state
    return {
        "functions": functions,
        "function_count": len(functions)
    }
```

**What it does:**
1. Reads `code` from state
2. Parses code to find function definitions
3. Extracts function names, line numbers, code
4. Returns updates: `functions` and `function_count`

**How it's used:**
- Node with `function_name: "extract_functions"` calls this
- State gets updated with `functions` and `function_count`
- Next node can read these values

#### Example: check_complexity

```python
@register_tool("check_complexity")
def check_complexity(state: Dict[str, Any]) -> Dict[str, Any]:
    functions = state.get("functions", [])  # Read from previous step
    
    complexity_scores = []
    for func in functions:
        lines = func.get("lines", [])
        complexity = 0
        
        # Count control flow keywords
        for line in lines:
            if any(keyword in line.lower() for keyword in ["if", "for", "while"]):
                complexity += 1
        
        complexity_score = min(100, (complexity * 10) + (len(lines) * 2))
        complexity_scores.append({
            "function_name": func["name"],
            "complexity": complexity_score
        })
    
    return {
        "complexity_scores": complexity_scores,
        "average_complexity": sum(c["complexity"] for c in complexity_scores) / len(complexity_scores)
    }
```

**What it does:**
1. Reads `functions` from state (set by previous node)
2. Calculates complexity for each function
3. Returns `complexity_scores` and `average_complexity`

#### Example: calculate_quality_score

```python
@register_tool("calculate_quality_score")
def calculate_quality_score(state: Dict[str, Any]) -> Dict[str, Any]:
    issue_count = state.get("issue_count", 0)
    avg_complexity = state.get("average_complexity", 0)
    
    # Calculate score (0-100)
    quality_score = 100.0
    quality_score -= min(50, issue_count * 5)  # Penalize issues
    quality_score -= min(30, avg_complexity * 0.3)  # Penalize complexity
    
    quality_score = max(0, min(100, quality_score))  # Clamp to 0-100
    
    return {"quality_score": quality_score}
```

**What it does:**
- Reads `issue_count` and `average_complexity` from state
- Calculates quality score (higher is better)
- Returns `quality_score`

---

## Example: Code Review Workflow Walkthrough

Let's trace through a complete execution:

### Graph Definition
```json
{
  "nodes": [
    {"id": "extract", "function_name": "extract_functions"},
    {"id": "complexity", "function_name": "check_complexity"},
    {"id": "detect", "function_name": "detect_issues"},
    {"id": "suggest", "function_name": "suggest_improvements"},
    {"id": "quality", "function_name": "calculate_quality_score"}
  ],
  "edges": [
    {"from_node": "extract", "to_node": "complexity"},
    {"from_node": "complexity", "to_node": "detect"},
    {"from_node": "detect", "to_node": "suggest"},
    {"from_node": "suggest", "to_node": "quality"}
  ],
  "entry_node": "extract"
}
```

### Initial State
```json
{
  "code": "def hello():\n    print('Hello')\n    return True"
}
```

### Execution Trace

**Step 1: Execute "extract" node**
```
Current State: {"code": "def hello():\n    print('Hello')\n    return True"}
Tool: extract_functions
Execution:
  - Parses code
  - Finds function "hello"
  - Extracts function info
Result: {
  "functions": [{"name": "hello", "start_line": 1, ...}],
  "function_count": 1
}
Updated State: {
  "code": "...",
  "functions": [...],
  "function_count": 1
}
Next Node: "complexity"
```

**Step 2: Execute "complexity" node**
```
Current State: {"code": "...", "functions": [...], "function_count": 1}
Tool: check_complexity
Execution:
  - Reads functions from state
  - Calculates complexity for each
  - Computes average
Result: {
  "complexity_scores": [{"function_name": "hello", "complexity": 5}],
  "average_complexity": 5.0
}
Updated State: {
  "code": "...",
  "functions": [...],
  "function_count": 1,
  "complexity_scores": [...],
  "average_complexity": 5.0
}
Next Node: "detect"
```

**Step 3: Execute "detect" node**
```
Current State: {...previous state...}
Tool: detect_issues
Execution:
  - Reads code and functions
  - Checks for issues (print statements, long lines, etc.)
  - Finds: print statement at line 2
Result: {
  "issues": [{"type": "print_statement", "line": 2, ...}],
  "issue_count": 1
}
Updated State: {
  ...previous state...,
  "issues": [...],
  "issue_count": 1
}
Next Node: "suggest"
```

**Step 4: Execute "suggest" node**
```
Current State: {...previous state...}
Tool: suggest_improvements
Execution:
  - Reads issues
  - Generates suggestions for each issue
Result: {
  "suggestions": [{"type": "improvement", "message": "Replace print with logging"}],
  "suggestion_count": 1
}
Updated State: {
  ...previous state...,
  "suggestions": [...],
  "suggestion_count": 1
}
Next Node: "quality"
```

**Step 5: Execute "quality" node**
```
Current State: {...previous state...}
Tool: calculate_quality_score
Execution:
  - Reads issue_count (1) and average_complexity (5.0)
  - Calculates: 100 - (1 * 5) - (5.0 * 0.3) = 93.5
Result: {
  "quality_score": 93.5
}
Updated State: {
  ...previous state...,
  "quality_score": 93.5
}
Next Node: None (end of workflow)
```

**Final Response:**
```json
{
  "run_id": "abc-123",
  "status": "completed",
  "final_state": {
    "code": "...",
    "functions": [...],
    "function_count": 1,
    "complexity_scores": [...],
    "average_complexity": 5.0,
    "issues": [...],
    "issue_count": 1,
    "suggestions": [...],
    "suggestion_count": 1,
    "quality_score": 93.5
  },
  "execution_log": [
    {"node_id": "extract", "status": "success", ...},
    {"node_id": "complexity", "status": "success", ...},
    {"node_id": "detect", "status": "success", ...},
    {"node_id": "suggest", "status": "success", ...},
    {"node_id": "quality", "status": "success", ...}
  ]
}
```

---

## Key Concepts Explained

### 1. State Management

**What is State?**
- A dictionary that flows through the workflow
- Each node reads from it and writes to it
- It accumulates data as workflow progresses

**How State Works:**
```python
# Initial state
state = {"code": "def hello(): ..."}

# After extract_functions
state = {
    "code": "def hello(): ...",
    "functions": [...],
    "function_count": 1
}

# After check_complexity
state = {
    "code": "def hello(): ...",
    "functions": [...],
    "function_count": 1,
    "complexity_scores": [...],
    "average_complexity": 5.0
}
```

**Key Points:**
- State is **immutable** when passed to functions (copied)
- Functions return **updates**, not full state
- Updates are **merged** into state (not replaced)

### 2. Node Execution

**What Happens When a Node Executes:**

1. **Lookup:** Find node definition by ID
2. **Get Tool:** Look up function by `function_name`
3. **Execute:** Call function with current state
4. **Update:** Merge function result into state
5. **Log:** Record execution in log
6. **Next:** Determine next node to execute
7. **Continue:** Recursively execute next node

**Recursive Execution:**
```python
_execute_node(graph, "extract", state)
  └─> _execute_single_node(...)
        └─> tool_func(state)  # extract_functions
        └─> state.update(result)
        └─> next_node = "complexity"
        └─> _execute_node(graph, "complexity", state)
              └─> _execute_single_node(...)
                    └─> tool_func(state)  # check_complexity
                    └─> state.update(result)
                    └─> next_node = "detect"
                    └─> _execute_node(graph, "detect", state)
                          └─> ... (continues recursively)
```

### 3. Branching (Conditional Routing)

**How It Works:**
- Edges can have optional `condition` field
- Condition is evaluated against current state
- First matching edge is followed

**Example:**
```json
{
  "edges": [
    {"from_node": "quality", "to_node": "loop", "condition": "quality_score < 70"},
    {"from_node": "quality", "to_node": "end", "condition": "quality_score >= 70"}
  ]
}
```

**Execution:**
```python
# After quality node, state has quality_score = 65
_get_next_node(...)
  └─> Find edges from "quality"
  └─> Evaluate: "quality_score < 70" → True (65 < 70)
  └─> Return "loop"

# If quality_score was 75:
_get_next_node(...)
  └─> Evaluate: "quality_score < 70" → False (75 < 70 is False)
  └─> Evaluate: "quality_score >= 70" → True (75 >= 70)
  └─> Return "end"
```

### 4. Looping

**How It Works:**
- Loop nodes have `loop_condition` and `loop_max_iterations`
- Condition is evaluated after each iteration
- If true: loop again
- If false: exit and continue

**Example:**
```json
{
  "id": "loop_check",
  "function_name": "apply_improvements",
  "node_type": "loop",
  "loop_condition": "quality_score < 70",
  "loop_max_iterations": 5
}
```

**Execution:**
```python
_execute_loop_node(...)
  └─> iteration = 1
  └─> Execute: apply_improvements(state)
  └─> State: quality_score = 65
  └─> Evaluate: "quality_score < 70" → True
  └─> _execute_loop_node(...)  # Loop again!
        └─> iteration = 2
        └─> Execute: apply_improvements(state)
        └─> State: quality_score = 68
        └─> Evaluate: "quality_score < 70" → True
        └─> _execute_loop_node(...)  # Loop again!
              └─> iteration = 3
              └─> Execute: apply_improvements(state)
              └─> State: quality_score = 72
              └─> Evaluate: "quality_score < 70" → False
              └─> Exit loop, proceed to next node
```

### 5. Tool Registration

**How Tools Are Registered:**

**At Import Time:**
```python
# When app/workflows/code_review.py is imported:
from ..tool_registry import register_tool

@register_tool("extract_functions")  # Decorator runs immediately
def extract_functions(state):
    ...

# This happens:
# 1. Python defines the function
# 2. Decorator executes: tool_registry.register("extract_functions", extract_functions)
# 3. Function is stored in registry
```

**At Runtime:**
```python
# When node executes:
tool_func = tool_registry.get("extract_functions")  # Lookup by name
result = tool_func(state)  # Call function
```

**Why This Pattern?**
- Graph definitions use string names (JSON-friendly)
- Functions are registered at import time
- Runtime lookup by name (decoupled)

---

## How to Explain This Code

### Elevator Pitch (30 seconds)
"This is a workflow engine that lets you define processes as graphs. You create nodes (steps) connected by edges (flow), and the engine executes them sequentially. Each node calls a function that reads from and writes to a shared state. It supports branching (conditional paths) and looping (repeat until condition). Think of it like a visual programming language or a factory assembly line."

### Detailed Explanation (5 minutes)

**1. Architecture Overview:**
"This is a FastAPI application with a graph execution engine. The API receives HTTP requests to create graphs and run workflows. The engine stores graph definitions and executes them node by node."

**2. Key Components:**
- **FastAPI** - HTTP API layer
- **Graph Engine** - Core execution engine
- **Tool Registry** - Maps function names to functions
- **Workflow Tools** - Actual business logic
- **Models** - Data structures with validation

**3. Execution Flow:**
"User creates a graph definition (nodes and edges). Then runs it with initial state. Engine starts at entry node, executes tool function, updates state, determines next node, and continues recursively until no more nodes."

**4. State Management:**
"State is a dictionary that flows through the workflow. Each function reads from it and returns updates. Updates are merged into state, so data accumulates as workflow progresses."

**5. Advanced Features:**
"Supports branching via edge conditions (e.g., 'if quality_score < 70, go to loop node'). Supports looping via loop nodes that repeat until condition is false or max iterations reached."

### Technical Deep Dive

**For Developers:**

**1. Design Patterns Used:**
- **Registry Pattern** - Tool registry maps names to functions
- **State Pattern** - WorkflowState manages execution state
- **Strategy Pattern** - Different node types handled differently
- **Decorator Pattern** - @register_tool decorator

**2. Data Structures:**
- Graphs stored as dictionaries (in-memory)
- State is a dictionary (mutable, passed by reference)
- Execution log is a list (append-only)

**3. Execution Model:**
- **Synchronous** - Nodes execute one at a time
- **Recursive** - _execute_node calls itself for next node
- **Depth-first** - Follows one path to completion

**4. Error Handling:**
- Graph validation on creation
- Tool lookup errors if function not found
- Execution errors logged but don't stop workflow (can be enhanced)

**5. Scalability Considerations:**
- Currently in-memory (data lost on restart)
- Single-threaded execution
- No persistence layer
- Could add: database, async execution, parallel nodes

### Common Questions & Answers

**Q: Why use a graph instead of linear code?**
A: Graphs are visual, reusable, and can be modified without code changes. They're great for workflows, pipelines, and processes that need to be configured rather than hardcoded.

**Q: How does state flow between nodes?**
A: State is a dictionary passed to each function. Functions read from it and return updates. Updates are merged into state, which is then passed to the next node.

**Q: What happens if a node fails?**
A: Currently, errors are logged and execution stops. The workflow status is set to "failed" and error details are in the execution log.

**Q: Can nodes execute in parallel?**
A: Not currently - execution is sequential. Could be enhanced to support parallel execution for independent nodes.

**Q: How are loops prevented from running forever?**
A: Loop nodes have `loop_max_iterations` - a safety limit. If exceeded, loop exits and workflow continues.

**Q: How do I add a new tool?**
A: Create a function decorated with `@register_tool("name")`, import the module in `main.py`, and reference it in graph definitions.

---

## Summary

This application is a **workflow execution engine** that:

1. **Accepts** graph definitions (nodes + edges) via API
2. **Stores** graphs in memory
3. **Executes** workflows by running nodes sequentially
4. **Manages** state that flows through the workflow
5. **Supports** branching (conditions) and looping
6. **Logs** execution history for debugging

**Key Innovation:**
- Decouples workflow definition from code
- Uses string-based tool lookup (flexible)
- State accumulates through workflow
- Recursive execution model (simple, elegant)

**Use Cases:**
- Code review pipelines
- Data processing workflows
- Multi-step AI agent workflows
- Business process automation
- Any sequential process with conditional logic

This architecture makes it easy to create, modify, and execute complex workflows without changing code - just modify the graph definition!

