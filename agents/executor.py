from typing import List
from llm.schemas import Plan, ToolResult
from tools.github_tool import search_repos
from tools.weather_tool import current_weather

def run_plan(plan: Plan) -> List[ToolResult]:
    results: List[ToolResult] = []

    for step in plan.steps:
        if not step.tool:
            results.append(ToolResult(step_id=step.id, tool="none", ok=True, data={"note": step.action}))
            continue

        try:
            if step.tool == "github.search_repos":
                q = (step.tool_args or {}).get("query", "")
                top_k = int((step.tool_args or {}).get("top_k", 5))
                data = search_repos(query=q, top_k=top_k)
                results.append(ToolResult(step_id=step.id, tool=step.tool, ok=True, data=data))

            elif step.tool == "weather.current":
                city = (step.tool_args or {}).get("city", "")
                units = (step.tool_args or {}).get("units", "metric")
                data = current_weather(city=city, units=units)
                results.append(ToolResult(step_id=step.id, tool=step.tool, ok=True, data=data))

            else:
                results.append(ToolResult(step_id=step.id, tool=step.tool, ok=False, error="Unknown tool"))
        except Exception as e:
            results.append(ToolResult(step_id=step.id, tool=step.tool, ok=False, error=str(e)))

    return results
