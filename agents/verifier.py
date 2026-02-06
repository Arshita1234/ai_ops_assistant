import os
import re
import json
from typing import List
from llm.schemas import FinalAnswer, Plan, ToolResult
from llm.client import get_provider, get_model, get_openai_client

VERIFIER_SYSTEM = """
You are the Verifier agent.

Return ONLY valid JSON (no markdown, no code fences) matching this structure EXACTLY:
{
  "task":"...",
  "plan":["..."],
  "results":[
    {"step_id":"...","tool":"...","ok":true,"data":{...},"error":null}
  ],
  "summary":"...",
  "output":{...},
  "limitations":["...", "..."]
}

Rules:
- If tool calls failed, be honest and still provide best-effort output.
- Add 2–5 limitations/tradeoffs.
"""

def _extract_first_json(text: str) -> str:
    m = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not m:
        raise ValueError("No JSON object found in LLM output.")
    return m.group(0)

def _verify_with_openai(payload: dict) -> str:
    client = get_openai_client()
    model = get_model()
    resp = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": VERIFIER_SYSTEM},
            {"role": "user", "content": json.dumps(payload)},
        ],
    )
    return resp.output_text

def _verify_with_gemini(payload: dict) -> str:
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

    prompt = VERIFIER_SYSTEM + "\n\nInput payload:\n" + json.dumps(payload)
    r = model.generate_content(prompt)
    return r.text

def verify_and_format(task: str, plan: Plan, results: List[ToolResult]) -> FinalAnswer:
    payload = {
        "task": task,
        "plan": plan.model_dump(),
        "results": [r.model_dump() for r in results],
    }
    provider = get_provider()
    text = _verify_with_gemini(payload) if provider == "gemini" else _verify_with_openai(payload)
    text = _extract_first_json(text)
    return FinalAnswer.model_validate_json(text)
