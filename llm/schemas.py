from pydantic import BaseModel, Field
from typing import Any, Dict, List, Literal, Optional,Union

ToolName = Literal["github.search_repos", "weather.current"]

class PlanStep(BaseModel):
    id: str = Field(..., description="Unique step id like step_1")
    action: str = Field(..., description="What to do in this step")
    tool: Optional[ToolName] = Field(None, description="Tool to call for this step, if any")
    tool_args: Optional[Dict[str, Any]] = Field(default=None, description="Arguments for the tool call")

class Plan(BaseModel):
    task: str
    steps: List[PlanStep]

class ToolResult(BaseModel):
    step_id: str
    tool: str
    ok: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class FinalAnswer(BaseModel):
    task: str
    # Allow either a list[str] OR the full structured plan dict
    plan: Union[List[str], Dict[str, Any]]
    results: List[ToolResult]
    summary: str
    output: Dict[str, Any] = Field(default_factory=dict)
    limitations: List[str] = Field(default_factory=list)
