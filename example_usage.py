"""
Example script to demonstrate the workflow engine API usage.
Run this after starting the FastAPI server.
"""
import requests
import json

BASE_URL = "http://localhost:8000"


def create_code_review_graph():
    """Create the code review workflow graph."""
    graph_definition = {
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
                    "name": "Quality Improvement Loop",
                    "function_name": "apply_improvements",
                    "node_type": "loop",
                    "loop_condition": "quality_score < 70",
                    "loop_max_iterations": 5
                }
            ],
            "edges": [
                {"from_node": "extract", "to_node": "complexity"},
                {"from_node": "complexity", "to_node": "detect"},
                {"from_node": "detect", "to_node": "suggest"},
                {"from_node": "suggest", "to_node": "quality"},
                {"from_node": "quality", "to_node": "loop_check"}
            ],
            "entry_node": "extract"
        }
    }
    
    response = requests.post(f"{BASE_URL}/graph/create", json=graph_definition)
    response.raise_for_status()
    result = response.json()
    print(f"✓ Graph created: {result['graph_id']}")
    return result["graph_id"]


def run_code_review(graph_id: str, code: str):
    """Run the code review workflow."""
    request_data = {
        "graph_id": graph_id,
        "initial_state": {
            "code": code
        }
    }
    
    response = requests.post(f"{BASE_URL}/graph/run", json=request_data)
    response.raise_for_status()
    result = response.json()
    return result


def main():
    """Main example execution."""
    print("=" * 60)
    print("Workflow Engine - Code Review Example")
    print("=" * 60)
    
    # Sample code to review
    sample_code = """
def calculate_total(items):
    total = 0
    for item in items:
        if item.price > 100:
            total = total + item.price * 0.9
        else:
            total = total + item.price
    print(f"Total: {total}")
    return total

def process_data(data):
    if data:
        if data.get('status') == 'active':
            if data.get('value') > 0:
                return data.get('value') * 2
            else:
                return 0
        else:
            return None
    return None
"""
    
    try:
        # Create graph
        print("\n1. Creating graph...")
        graph_id = create_code_review_graph()
        
        # Run workflow
        print("\n2. Running workflow...")
        result = run_code_review(graph_id, sample_code)
        
        # Display results
        print("\n3. Results:")
        print(f"   Run ID: {result['run_id']}")
        print(f"   Status: {result['status']}")
        print(f"\n   Final Quality Score: {result['final_state'].get('quality_score', 'N/A'):.2f}")
        print(f"   Function Count: {result['final_state'].get('function_count', 0)}")
        print(f"   Issue Count: {result['final_state'].get('issue_count', 0)}")
        
        print(f"\n   Execution Log ({len(result['execution_log'])} steps):")
        for i, log in enumerate(result['execution_log'], 1):
            iteration_info = f" (iteration {log.get('iteration')})" if log.get('iteration') else ""
            print(f"   {i}. {log['node_name']}{iteration_info} - {log['status']}")
        
        # Show issues if any
        issues = result['final_state'].get('issues', [])
        if issues:
            print(f"\n   Detected Issues:")
            for issue in issues[:5]:  # Show first 5
                print(f"   - {issue.get('message', 'Unknown issue')}")
        
        # Show suggestions if any
        suggestions = result['final_state'].get('suggestions', [])
        if suggestions:
            print(f"\n   Suggestions:")
            for suggestion in suggestions[:5]:  # Show first 5
                print(f"   - {suggestion.get('message', 'Unknown suggestion')}")
        
        print("\n" + "=" * 60)
        print("Example completed successfully!")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\n✗ Error: Could not connect to the API.")
        print("   Make sure the FastAPI server is running:")
        print("   uvicorn app.main:app --reload")
    except Exception as e:
        print(f"\n✗ Error: {e}")


if __name__ == "__main__":
    main()

