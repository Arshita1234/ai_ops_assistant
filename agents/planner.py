import os
import re
from llm.schemas import Plan
from llm.client import get_provider, get_model, get_openai_client

PLANNER_SYSTEM = """
You are the Planner agent for an AI Operations Assistant.

Return ONLY valid JSON (no markdown, no code fences) matching this schema EXACTLY:
{
  "task": "<original task>",
  "steps": [
    {"id":"step_1","action":"...", "tool":"github.search_repos", "tool_args":{"query":"...", "top_k":5}},
    {"id":"step_2","action":"...", "tool":"weather.current", "tool_args":{"city":"Mumbai","units":"metric"}},
    {"id":"step_3","action":"...", "tool": null, "tool_args": null}
  ]
}

Rules:
- 2–6 steps
- tool is one of: "github.search_repos", "weather.current", or null
- tool_args is an object when tool is set, else null
"""

def _extract_first_json(text: str) -> str:
    # If model includes extra text, extract first {...}
    m = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not m:
        raise ValueError("No JSON object found in LLM output.")
    return m.group(0)

def _plan_with_openai(task: str) -> str:
    client = get_openai_client()
    model = get_model()
    resp = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": PLANNER_SYSTEM},
            {"role": "user", "content": task},
        ],
    )
    return resp.output_text

def _plan_with_gemini(task: str) -> str:
    import google.generativeai as genai

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment.")

    genai.configure(api_key=api_key)

    # Auto-pick a model that supports generateContent
    models = genai.list_models()
    candidates = []
    for m in models:
        methods = getattr(m, "supported_generation_methods", []) or []
        if "generateContent" in methods:
            candidates.append(m.name)

    if not candidates:
        raise RuntimeError("No Gemini models available for generateContent on this API key.")

    model = genai.GenerativeModel(candidates[0])

    prompt = PLANNER_SYSTEM + "\n\nUser task:\n" + task
    r = model.generate_content(prompt)
    return r.text

def make_plan(task: str) -> Plan:
    provider = get_provider()
    text = _plan_with_gemini(task) if provider == "gemini" else _plan_with_openai(task)
    text = _extract_first_json(text)
    return Plan.model_validate_json(text)
