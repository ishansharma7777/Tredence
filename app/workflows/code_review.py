"""
Code Review Mini-Agent Workflow Example
This workflow demonstrates:
1. Extract functions
2. Check complexity
3. Detect basic issues
4. Suggest improvements
5. Loop until quality_score >= threshold
"""
from typing import Dict, Any
from ..tool_registry import register_tool


@register_tool("extract_functions")
def extract_functions(state: Dict[str, Any]) -> Dict[str, Any]:
    """Extract functions from code."""
    code = state.get("code", "")
    
    # Simple function extraction (rule-based)
    functions = []
    lines = code.split("\n")
    current_function = None
    
    for i, line in enumerate(lines):
        if "def " in line:
            if current_function:
                functions.append(current_function)
            func_name = line.split("def ")[1].split("(")[0].strip()
            current_function = {
                "name": func_name,
                "start_line": i + 1,
                "end_line": i + 1,
                "lines": []
            }
        elif current_function:
            current_function["lines"].append(line)
            current_function["end_line"] = i + 1
    
    if current_function:
        functions.append(current_function)
    
    return {
        "functions": functions,
        "function_count": len(functions)
    }


@register_tool("check_complexity")
def check_complexity(state: Dict[str, Any]) -> Dict[str, Any]:
    """Check complexity of extracted functions."""
    functions = state.get("functions", [])
    complexity_scores = []
    
    for func in functions:
        lines = func.get("lines", [])
        line_count = len(lines)
        
        # Simple complexity: count control flow keywords
        complexity = 0
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in ["if ", "elif ", "else:", "for ", "while ", "try:", "except"]):
                complexity += 1
        
        # Normalize complexity score (0-100, lower is better)
        complexity_score = min(100, (complexity * 10) + (line_count * 2))
        
        complexity_scores.append({
            "function_name": func["name"],
            "complexity": complexity_score,
            "line_count": line_count
        })
    
    avg_complexity = sum(c["complexity"] for c in complexity_scores) / len(complexity_scores) if complexity_scores else 0
    
    return {
        "complexity_scores": complexity_scores,
        "average_complexity": avg_complexity
    }


@register_tool("detect_issues")
def detect_issues(state: Dict[str, Any]) -> Dict[str, Any]:
    """Detect basic code issues."""
    code = state.get("code", "")
    functions = state.get("functions", [])
    issues = []
    
    lines = code.split("\n")
    
    # Check for common issues
    for i, line in enumerate(lines):
        line_num = i + 1
        
        # Long lines
        if len(line) > 100:
            issues.append({
                "type": "long_line",
                "line": line_num,
                "message": f"Line {line_num} exceeds 100 characters"
            })
        
        # TODO/FIXME comments
        if "TODO" in line.upper() or "FIXME" in line.upper():
            issues.append({
                "type": "todo_comment",
                "line": line_num,
                "message": f"TODO/FIXME found at line {line_num}"
            })
        
        # Print statements (should use logging)
        if line.strip().startswith("print("):
            issues.append({
                "type": "print_statement",
                "line": line_num,
                "message": f"Print statement found at line {line_num}, consider using logging"
            })
    
    # Check function complexity
    complexity_scores = state.get("complexity_scores", [])
    for comp in complexity_scores:
        if comp["complexity"] > 50:
            issues.append({
                "type": "high_complexity",
                "function": comp["function_name"],
                "message": f"Function {comp['function_name']} has high complexity ({comp['complexity']:.1f})"
            })
    
    issue_count = len(issues)
    
    return {
        "issues": issues,
        "issue_count": issue_count
    }


@register_tool("suggest_improvements")
def suggest_improvements(state: Dict[str, Any]) -> Dict[str, Any]:
    """Suggest improvements based on detected issues."""
    issues = state.get("issues", [])
    suggestions = []
    
    for issue in issues:
        if issue["type"] == "long_line":
            suggestions.append({
                "type": "refactor",
                "message": f"Break down line {issue['line']} into multiple lines"
            })
        elif issue["type"] == "high_complexity":
            suggestions.append({
                "type": "refactor",
                "message": f"Refactor function {issue['function']} to reduce complexity"
            })
        elif issue["type"] == "print_statement":
            suggestions.append({
                "type": "improvement",
                "message": f"Replace print statement at line {issue['line']} with proper logging"
            })
    
    return {
        "suggestions": suggestions,
        "suggestion_count": len(suggestions)
    }


@register_tool("apply_improvements")
def apply_improvements(state: Dict[str, Any]) -> Dict[str, Any]:
    """Apply improvements to reduce issues (simulated)."""
    issue_count = state.get("issue_count", 0)
    issues = state.get("issues", [])
    
    # Simulate applying improvements: reduce issue count
    # In a real scenario, this would modify the code
    improvements_applied = min(2, issue_count)  # Fix up to 2 issues per iteration
    new_issue_count = max(0, issue_count - improvements_applied)
    
    # Remove some issues (simulate fixing them)
    remaining_issues = issues[improvements_applied:] if improvements_applied > 0 else issues
    
    # Recalculate quality after improvements
    avg_complexity = state.get("average_complexity", 0)
    quality_score = 100.0
    quality_score -= min(50, new_issue_count * 5)
    quality_score -= min(30, avg_complexity * 0.3)
    quality_score = max(0, min(100, quality_score))
    
    return {
        "issue_count": new_issue_count,
        "issues": remaining_issues,
        "improvements_applied": improvements_applied,
        "quality_score": quality_score
    }


@register_tool("calculate_quality_score")
def calculate_quality_score(state: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate overall quality score."""
    issue_count = state.get("issue_count", 0)
    avg_complexity = state.get("average_complexity", 0)
    function_count = state.get("function_count", 1)
    
    # Calculate quality score (0-100, higher is better)
    # Penalize issues and complexity
    quality_score = 100.0
    quality_score -= min(50, issue_count * 5)  # Max 50 point penalty for issues
    quality_score -= min(30, avg_complexity * 0.3)  # Max 30 point penalty for complexity
    
    # Ensure score is between 0 and 100
    quality_score = max(0, min(100, quality_score))
    
    return {
        "quality_score": quality_score
    }

