# Setup Guide - Workflow Engine Assignment

This guide explains how to set up and run the workflow engine, and what changes you might need to make.

## Quick Start

### 1. Install Python Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run the Server

```bash
uvicorn app.main:app --reload
```

The API will be available at:
- **API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 3. Test the API

You can use the provided example script:

```bash
python example_usage.py
```

Or use the Swagger UI at http://localhost:8000/docs to interact with the API directly.

## Configuration Changes

### ✅ No API Keys Required

**Good news!** This implementation does **NOT** require any API keys or external service configurations. All tools are rule-based Python functions that work entirely locally.

### If You Want to Add External Services

If you decide to enhance the workflow with external APIs (e.g., OpenAI, GitHub API, etc.), here's where you would add API keys:

#### Option 1: Environment Variables (Recommended)

1. Create a `.env` file in the project root:
   ```
   OPENAI_API_KEY=your-key-here
   GITHUB_TOKEN=your-token-here
   ```

2. Install python-dotenv:
   ```bash
   pip install python-dotenv
   ```

3. Load in `app/main.py`:
   ```python
   from dotenv import load_dotenv
   import os
   
   load_dotenv()
   OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
   ```

#### Option 2: Configuration File

Create `app/config.py`:
```python
import os

class Config:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
```

#### Option 3: Direct in Code (Not Recommended)

You could hardcode keys in the tool functions, but this is **NOT recommended** for security reasons.

**Current Status**: No changes needed - the assignment works without any API keys!

## Database Configuration (Optional)

Currently, graphs and runs are stored **in memory**. This means:
- Data is lost when the server restarts
- Perfect for testing and development
- No database setup required

### If You Want to Add Persistence

To add SQLite (simplest option):

1. Install SQLAlchemy:
   ```bash
   pip install sqlalchemy
   ```

2. Create `app/database.py`:
   ```python
   from sqlalchemy import create_engine
   from sqlalchemy.orm import sessionmaker
   
   SQLALCHEMY_DATABASE_URL = "sqlite:///./workflow.db"
   engine = create_engine(SQLALCHEMY_DATABASE_URL)
   SessionLocal = sessionmaker(bind=engine)
   ```

3. Modify `app/graph_engine.py` to use database instead of dictionaries.

**Current Status**: No changes needed - in-memory storage works fine for the assignment!

## Port Configuration

By default, the server runs on port **8000**.

### To Change the Port

```bash
uvicorn app.main:app --reload --port 8080
```

Or set environment variable:
```bash
export PORT=8080  # Linux/Mac
set PORT=8080     # Windows
```

## CORS Configuration

CORS is currently enabled for all origins (`allow_origins=["*"]`).

### To Restrict CORS

Edit `app/main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Only allow specific origin
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

**Current Status**: No changes needed - current CORS settings work for development!

## Adding Custom Tools

To add your own tools:

1. Create a new file in `app/workflows/` or edit existing ones
2. Use the `@register_tool` decorator:

```python
from app.tool_registry import register_tool
from typing import Dict, Any

@register_tool("my_custom_tool")
def my_custom_tool(state: Dict[str, Any]) -> Dict[str, Any]:
    """Tool description."""
    # Read from state
    value = state.get("input_key")
    
    # Process
    result = process(value)
    
    # Return state updates
    return {
        "output_key": result,
        "processed": True
    }
```

3. Import the module in `app/main.py` to register tools:
```python
from .workflows import my_custom_workflow
```

## Project Structure

```
tredence/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app and endpoints
│   ├── models.py            # Pydantic models
│   ├── graph_engine.py      # Core workflow engine
│   ├── tool_registry.py     # Tool registration
│   └── workflows/
│       ├── __init__.py
│       └── code_review.py   # Example workflow
├── requirements.txt
├── README.md
├── SETUP_GUIDE.md
├── example_usage.py
└── .gitignore
```

## Troubleshooting

### Port Already in Use

If port 8000 is already in use:
```bash
# Find process using port (Windows)
netstat -ano | findstr :8000

# Kill process or use different port
uvicorn app.main:app --reload --port 8001
```

### Import Errors

Make sure you're running from the project root:
```bash
cd C:\Users\Lenovo\tredence
uvicorn app.main:app --reload
```

### Module Not Found

Ensure virtual environment is activated and dependencies are installed:
```bash
pip install -r requirements.txt
```

## Testing Checklist

- [ ] Server starts without errors
- [ ] Swagger UI loads at http://localhost:8000/docs
- [ ] Can create a graph via POST /graph/create
- [ ] Can run a graph via POST /graph/run
- [ ] Can get run state via GET /graph/state/{run_id}
- [ ] Example script runs successfully

## Summary of Required Changes

**✅ NONE!** The assignment is ready to run as-is:

1. ✅ **No API keys needed** - all tools are local Python functions
2. ✅ **No database setup needed** - uses in-memory storage
3. ✅ **No external services** - completely self-contained
4. ✅ **No configuration files** - uses defaults

Just install dependencies and run!

## Next Steps

1. Read `README.md` for detailed API documentation
2. Try the example workflow using `example_usage.py`
3. Explore the Swagger UI at http://localhost:8000/docs
4. Create your own workflows and tools!

