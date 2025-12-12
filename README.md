# Workflow Engine - AI Engineering Assignment

A minimal workflow/graph engine built with FastAPI that supports nodes, state management, branching, and looping. This implementation demonstrates a simplified version of LangGraph-like functionality.

## Features

- **Graph Engine**: Define workflows with nodes and edges
- **State Management**: Shared state flows through nodes
- **Branching**: Conditional routing based on state values
- **Looping**: Execute nodes repeatedly until conditions are met
- **Tool Registry**: Register and use Python functions as tools
- **REST API**: FastAPI endpoints for graph creation and execution

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── models.py            # Pydantic models
│   ├── graph_engine.py      # Core workflow engine
│   ├── tool_registry.py     # Tool registration system
│   └── workflows/
│       ├── __init__.py
│       └── code_review.py   # Example workflow (Code Review Mini-Agent)
├── requirements.txt
└── README.md
```

## Installation

1. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

API documentation (Swagger UI): `http://localhost:8000/docs`

## API Endpoints

### 1. POST `/graph/create`
Create a new graph definition.

**Request Body:**
```json
{
  "name": "code_review",
  "definition": {
    "nodes": [
      {
        "id": "extract",
        "name": "Extract Functions",
        "function_name": "extract_functions",
        "node_type": "standard"
      },
      {
        "id": "complexity",
        "name": "Check Complexity",
        "function_name": "check_complexity",
        "node_type": "standard"
      },
      {
        "id": "detect",
        "name": "Detect Issues",
        "function_name": "detect_issues",
        "node_type": "standard"
      },
      {
        "id": "suggest",
        "name": "Suggest Improvements",
        "function_name": "suggest_improvements",
        "node_type": "standard"
      },
      {
        "id": "quality",
        "name": "Calculate Quality",
        "function_name": "calculate_quality_score",
        "node_type": "standard"
      },
      {
        "id": "loop_check",
        "name": "Quality Check Loop",
        "function_name": "calculate_quality_score",
        "node_type": "loop",
        "loop_condition": "quality_score < 70",
        "loop_max_iterations": 10
      }
    ],
    "edges": [
      {"from_node": "extract", "to_node": "complexity"},
      {"from_node": "complexity", "to_node": "detect"},
      {"from_node": "detect", "to_node": "suggest"},
      {"from_node": "suggest", "to_node": "quality"},
      {"from_node": "quality", "to_node": "loop_check"},
      {"from_node": "loop_check", "to_node": "detect", "condition": "quality_score < 70"}
    ],
    "entry_node": "extract"
  }
}
```

**Response:**
```json
{
  "graph_id": "uuid-here",
  "name": "code_review"
}
```

### 2. POST `/graph/run`
Execute a graph workflow.

**Request Body:**
```json
{
  "graph_id": "your-graph-id-here",
  "initial_state": {
    "code": "def hello():\n    print('Hello World')\n    if True:\n        return False"
  }
}
```

**Response:**
```json
{
  "run_id": "run-uuid",
  "final_state": {
    "code": "...",
    "functions": [...],
    "quality_score": 75.5
  },
  "execution_log": [
    {
      "node_id": "extract",
      "node_name": "Extract Functions",
      "timestamp": "2024-01-01T12:00:00",
      "state_snapshot": {...},
      "status": "success"
    }
  ],
  "status": "completed"
}
```

### 3. GET `/graph/state/{run_id}`
Get the current state of a workflow run.

**Response:**
```json
{
  "run_id": "run-uuid",
  "current_state": {...},
  "current_node": "quality",
  "execution_log": [...],
  "status": "running"
}
```

### 4. GET `/tools`
List all available tools.

## Example Workflow: Code Review Mini-Agent

The included example workflow (`app/workflows/code_review.py`) demonstrates:

1. **Extract Functions**: Parses code and extracts function definitions
2. **Check Complexity**: Calculates complexity scores for each function
3. **Detect Issues**: Identifies code smells (long lines, TODOs, print statements, etc.)
4. **Suggest Improvements**: Generates improvement suggestions
5. **Calculate Quality Score**: Computes overall code quality (0-100)
6. **Loop**: Repeats until quality score meets threshold

### Running the Example

1. Create the graph using the `/graph/create` endpoint with the example definition above
2. Run the graph with code in the initial state
3. Check the execution log to see each step

## How the Workflow Engine Works

### Nodes
- **Standard Nodes**: Execute a tool function and update state
- **Conditional Nodes**: Can branch based on state conditions
- **Loop Nodes**: Execute repeatedly until a condition is met or max iterations reached

### State
- Shared dictionary that flows through all nodes
- Each node can read and modify the state
- State snapshots are logged at each step

### Edges
- Define the flow between nodes
- Can have optional conditions for branching
- If multiple edges exist, conditions determine which path to take

### Branching
- Edges can have conditions like `"quality_score >= 70"`
- Conditions are evaluated against the current state
- Supports operators: `>`, `<`, `>=`, `<=`, `==`, `!=`

### Looping
- Loop nodes execute until their `loop_condition` is false
- Maximum iterations can be set for safety
- Each iteration is logged with an iteration number

## Adding Custom Tools

To add a new tool, use the `@register_tool` decorator:

```python
from app.tool_registry import register_tool

@register_tool("my_tool_name")
def my_tool(state: Dict[str, Any]) -> Dict[str, Any]:
    """Tool description."""
    # Read from state
    value = state.get("some_key")
    
    # Do processing
    result = process(value)
    
    # Return updates to state
    return {
        "result": result,
        "processed": True
    }
```

Tools must:
- Accept a `Dict[str, Any]` (the current state)
- Return a `Dict[str, Any]` (updates to apply to state)
- Be registered before the graph runs

## Configuration

### No API Keys Required
This implementation does not require any API keys or external services. All tools are rule-based Python functions.

### Database Storage
Currently, graphs and runs are stored in memory. To persist data:
- Add SQLite/PostgreSQL support
- Modify `graph_engine.py` to use database instead of dictionaries
- Add migration scripts if needed

## Testing

You can test the API using:
- Swagger UI: `http://localhost:8000/docs`
- curl commands
- Postman or similar tools
- Python requests library

Example curl command:
```bash
curl -X POST "http://localhost:8000/graph/create" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "test",
    "definition": {
      "nodes": [{"id": "n1", "name": "Node 1", "function_name": "extract_functions"}],
      "edges": [],
      "entry_node": "n1"
    }
  }'
```

## What Would Be Improved With More Time

1. **Persistence**: Add database storage (SQLite/PostgreSQL) for graphs and runs
2. **WebSocket Support**: Stream execution logs in real-time
3. **Async Execution**: Make long-running nodes truly async
4. **Error Recovery**: Better error handling and retry mechanisms
5. **Graph Visualization**: Add endpoint to visualize graph structure
6. **State Validation**: Schema validation for state at each node
7. **Parallel Execution**: Support for parallel node execution
8. **Caching**: Cache tool results for idempotent operations
9. **Authentication**: Add API key or OAuth authentication
10. **Monitoring**: Add metrics and health check endpoints
11. **Testing**: Comprehensive unit and integration tests
12. **Documentation**: More detailed API documentation with examples

## Design Decisions

- **In-Memory Storage**: Chosen for simplicity; easy to swap for database
- **Pydantic Models**: Type safety and validation
- **Tool Registry Pattern**: Clean separation of concerns
- **State Snapshots**: Full state logged at each step for debugging
- **Simple Condition Evaluation**: Basic string parsing; could be enhanced with AST
- **Synchronous Execution**: Simpler to reason about; async can be added later

## License

This is an assignment submission for AI Engineering Internship evaluation.

