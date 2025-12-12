# How to Run the Workflow Engine Program

This guide provides detailed, step-by-step instructions on how to set up and run the Workflow Engine application.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Installation Steps](#installation-steps)
3. [Running the Server](#running-the-server)
4. [Verifying the Installation](#verifying-the-installation)
5. [Using the API](#using-the-api)
6. [Running the Example Script](#running-the-example-script)
7. [Using Swagger UI](#using-swagger-ui)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before you begin, ensure you have:

1. **Python 3.8 or higher** installed on your system
   - Check your Python version: `python --version` or `python3 --version`
   - If not installed, download from [python.org](https://www.python.org/downloads/)

2. **pip** (Python package installer)
   - Usually comes with Python installation
   - Check: `pip --version` or `pip3 --version`

3. **A terminal/command prompt** (PowerShell, CMD, or Terminal)

4. **Internet connection** (for downloading packages)

---

## Installation Steps

### Step 1: Navigate to the Project Directory

Open your terminal/command prompt and navigate to the project folder:

```bash
cd C:\Users\Lenovo\OneDrive\Desktop\tredence
```

**For Windows PowerShell:**
```powershell
cd "C:\Users\Lenovo\OneDrive\Desktop\tredence"
```

### Step 2: Create a Virtual Environment (Recommended)

Creating a virtual environment isolates the project dependencies from other Python projects.

**On Windows:**
```bash
python -m venv venv
```

**On macOS/Linux:**
```bash
python3 -m venv venv
```

This creates a `venv` folder in your project directory.

### Step 3: Activate the Virtual Environment

**On Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**On Windows (CMD):**
```cmd
venv\Scripts\activate.bat
```

**On macOS/Linux:**
```bash
source venv/bin/activate
```

**Success indicator:** You should see `(venv)` at the beginning of your command prompt, like:
```
(venv) PS C:\Users\Lenovo\OneDrive\Desktop\tredence>
```

**Note for Windows PowerShell:** If you get an execution policy error, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 4: Install Dependencies

With the virtual environment activated, install all required packages:

```bash
pip install -r requirements.txt
```

This will install:
- `fastapi` - Web framework for building APIs
- `uvicorn` - ASGI server to run FastAPI
- `pydantic` - Data validation library
- `python-multipart` - For handling form data

**Expected output:** You should see packages being downloaded and installed. Wait until you see "Successfully installed..." messages.

**Verify installation:**
```bash
pip list
```

You should see `fastapi`, `uvicorn`, `pydantic`, and `python-multipart` in the list.

---

## Running the Server

### Step 1: Ensure Virtual Environment is Activated

Make sure you see `(venv)` in your terminal prompt. If not, reactivate it (see Step 3 above).

### Step 2: Start the FastAPI Server

Run the following command:

```bash
uvicorn app.main:app --reload
```

**What this does:**
- `uvicorn` - The ASGI server
- `app.main:app` - Points to the FastAPI app in `app/main.py`
- `--reload` - Automatically restarts the server when code changes (useful for development)

**Expected output:**
```
INFO:     Will watch for changes in these directories: ['C:\\Users\\Lenovo\\OneDrive\\Desktop\\tredence']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [xxxxx] using WatchFiles
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Step 3: Keep the Server Running

**Important:** Keep this terminal window open and the server running. The server must be running for the API to work.

**To stop the server:** Press `CTRL+C` in the terminal where the server is running.

---

## Verifying the Installation

### Method 1: Check the Root Endpoint

Open your web browser and navigate to:
```
http://localhost:8000
```

You should see a JSON response:
```json
{
  "message": "Workflow Engine API",
  "version": "1.0.0",
  "endpoints": {
    "POST /graph/create": "Create a new graph definition",
    "POST /graph/run": "Run a graph workflow",
    "GET /graph/state/{run_id}": "Get workflow run state",
    "GET /tools": "List available tools"
  }
}
```

### Method 2: Check Available Tools

Navigate to:
```
http://localhost:8000/tools
```

You should see a list of available tools (like `extract_functions`, `check_complexity`, etc.).

### Method 3: Access Swagger UI

Navigate to:
```
http://localhost:8000/docs
```

You should see an interactive API documentation interface.

---

## Using the API

### Option 1: Using the Example Script (Easiest)

The project includes an `example_usage.py` script that demonstrates how to use the API.

**Prerequisites:** Make sure the server is running (see [Running the Server](#running-the-server)).

**Steps:**

1. Open a **new terminal window** (keep the server running in the first terminal)

2. Navigate to the project directory:
   ```bash
   cd C:\Users\Lenovo\OneDrive\Desktop\tredence
   ```

3. Activate the virtual environment (if not already activated):
   ```bash
   .\venv\Scripts\Activate.ps1
   ```

4. Run the example script:
   ```bash
   python example_usage.py
   ```

**Expected output:**
```
============================================================
Workflow Engine - Code Review Example
============================================================

1. Creating graph...
✓ Graph created: <graph-id>

2. Running workflow...

3. Results:
   Run ID: <run-id>
   Status: completed
   
   Final Quality Score: XX.XX
   Function Count: X
   Issue Count: X
   
   Execution Log (X steps):
   1. Extract Functions - success
   2. Check Complexity - success
   ...
```

### Option 2: Using Swagger UI (Interactive)

1. Open your browser and go to: `http://localhost:8000/docs`

2. You'll see all available endpoints with "Try it out" buttons.

3. **To create a graph:**
   - Click on `POST /graph/create`
   - Click "Try it out"
   - Edit the request body with your graph definition
   - Click "Execute"
   - Copy the `graph_id` from the response

4. **To run a graph:**
   - Click on `POST /graph/run`
   - Click "Try it out"
   - Enter the `graph_id` from step 3
   - Add your `initial_state` (e.g., `{"code": "def hello():\n    return True"}`)
   - Click "Execute"
   - View the results

5. **To check run state:**
   - Click on `GET /graph/state/{run_id}`
   - Click "Try it out"
   - Enter the `run_id` from step 4
   - Click "Execute"

### Option 3: Using curl (Command Line)

**Create a graph:**
```bash
curl -X POST "http://localhost:8000/graph/create" ^
  -H "Content-Type: application/json" ^
  -d "{\"name\": \"test\", \"definition\": {\"nodes\": [{\"id\": \"n1\", \"name\": \"Node 1\", \"function_name\": \"extract_functions\"}], \"edges\": [], \"entry_node\": \"n1\"}}"
```

**Run a graph:**
```bash
curl -X POST "http://localhost:8000/graph/run" ^
  -H "Content-Type: application/json" ^
  -d "{\"graph_id\": \"your-graph-id\", \"initial_state\": {\"code\": \"def hello():\\n    return True\"}}"
```

**Note:** Replace `^` with `\` on Linux/Mac, and use proper JSON escaping.

### Option 4: Using Python requests

Create a new Python file:

```python
import requests

BASE_URL = "http://localhost:8000"

# Create graph
response = requests.post(f"{BASE_URL}/graph/create", json={
    "name": "my_graph",
    "definition": {
        "nodes": [
            {"id": "n1", "name": "Node 1", "function_name": "extract_functions"}
        ],
        "edges": [],
        "entry_node": "n1"
    }
})
graph_id = response.json()["graph_id"]
print(f"Graph ID: {graph_id}")

# Run graph
response = requests.post(f"{BASE_URL}/graph/run", json={
    "graph_id": graph_id,
    "initial_state": {"code": "def hello():\n    return True"}
})
result = response.json()
print(f"Status: {result['status']}")
```

---

## Using Swagger UI

Swagger UI is the easiest way to interact with the API without writing code.

### Accessing Swagger UI

1. Make sure the server is running
2. Open: `http://localhost:8000/docs`

### Features:

- **Interactive API Documentation**: See all endpoints with descriptions
- **Try it out**: Test endpoints directly from the browser
- **Request/Response Examples**: See example payloads
- **Schema Validation**: Understand required fields and data types

### Step-by-Step Example:

1. **View Available Tools:**
   - Click `GET /tools`
   - Click "Try it out"
   - Click "Execute"
   - See the list of available tools

2. **Create a Code Review Graph:**
   - Click `POST /graph/create`
   - Click "Try it out"
   - Replace the request body with:
   ```json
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
   ```
   - Click "Execute"
   - Copy the `graph_id` from the response

3. **Run the Graph:**
   - Click `POST /graph/run`
   - Click "Try it out"
   - Enter the `graph_id` from step 2
   - Enter initial state:
   ```json
   {
     "graph_id": "your-graph-id-here",
     "initial_state": {
       "code": "def hello():\n    print('Hello')\n    return True"
     }
   }
   ```
   - Click "Execute"
   - View the results including execution log and final state

---

## Troubleshooting

### Problem: "python: command not found" or "python: not recognized"

**Solution:**
- Use `python3` instead of `python` (on macOS/Linux)
- Or ensure Python is installed and added to PATH
- On Windows, try `py` instead of `python`

### Problem: "pip: command not found"

**Solution:**
- Use `pip3` instead of `pip`
- Or install pip: `python -m ensurepip --upgrade`
- On Windows, try `py -m pip`

### Problem: "ModuleNotFoundError: No module named 'app'"

**Solution:**
- Make sure you're running from the project root directory
- Check that you're in: `C:\Users\Lenovo\OneDrive\Desktop\tredence`
- Verify the `app` folder exists

### Problem: Port 8000 is already in use

**Error message:**
```
ERROR: [Errno 10048] Only one usage of each socket address is normally permitted
```

**Solution:**
1. **Find what's using the port (Windows):**
   ```powershell
   netstat -ano | findstr :8000
   ```
   Note the PID (last number)

2. **Kill the process:**
   ```powershell
   taskkill /PID <PID> /F
   ```

3. **Or use a different port:**
   ```bash
   uvicorn app.main:app --reload --port 8001
   ```
   Then access at `http://localhost:8001`

### Problem: "Cannot activate virtual environment"

**Windows PowerShell Error:**
```
.ps1 cannot be loaded because running scripts is disabled on this system
```

**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
Then try activating again.

### Problem: "Connection refused" when running example_usage.py

**Solution:**
- Make sure the FastAPI server is running in another terminal
- Check the server is accessible: `http://localhost:8000`
- Verify the port matches (default is 8000)

### Problem: Import errors when starting server

**Error:**
```
ModuleNotFoundError: No module named 'fastapi'
```

**Solution:**
1. Make sure virtual environment is activated (see `(venv)` in prompt)
2. Reinstall dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Problem: Server starts but endpoints return 404

**Solution:**
- Check you're accessing the correct URL: `http://localhost:8000`
- Verify the server started without errors
- Check the server logs for error messages

### Problem: "Graph not found" error

**Solution:**
- Graphs are stored in memory - if the server restarts, all graphs are lost
- Create a new graph using `/graph/create` endpoint
- Use the new `graph_id` for running

---

## Quick Reference Commands

### Start Server
```bash
uvicorn app.main:app --reload
```

### Run Example Script
```bash
python example_usage.py
```

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Activate Virtual Environment (Windows)
```powershell
.\venv\Scripts\Activate.ps1
```

### Activate Virtual Environment (Linux/Mac)
```bash
source venv/bin/activate
```

### Deactivate Virtual Environment
```bash
deactivate
```

---

## Next Steps

Once you have the server running:

1. **Explore the API** using Swagger UI: `http://localhost:8000/docs`
2. **Run the example** script: `python example_usage.py`
3. **Read the README.md** for detailed API documentation
4. **Check SETUP_GUIDE.md** for configuration options
5. **Create your own workflows** by adding custom tools

---

## Summary

**To run the program:**

1. ✅ Install Python 3.8+
2. ✅ Navigate to project directory
3. ✅ Create virtual environment: `python -m venv venv`
4. ✅ Activate virtual environment: `.\venv\Scripts\Activate.ps1` (Windows)
5. ✅ Install dependencies: `pip install -r requirements.txt`
6. ✅ Start server: `uvicorn app.main:app --reload`
7. ✅ Access API: `http://localhost:8000`
8. ✅ Use Swagger UI: `http://localhost:8000/docs`
9. ✅ Run example: `python example_usage.py` (in a new terminal)

**That's it!** The program should now be running and ready to use.

