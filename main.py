import os
import traceback
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from agents.planner import make_plan
from agents.executor import run_plan
from agents.verifier import verify_and_format

load_dotenv()
app = FastAPI(title="AI Ops Assistant", version="1.0")

class TaskRequest(BaseModel):
    task: str

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/debug/env")
def debug_env():
    return {
        "LLM_PROVIDER": os.getenv("LLM_PROVIDER"),
        "HAS_GEMINI_API_KEY": bool(os.getenv("GEMINI_API_KEY")),
        "HAS_OPENAI_API_KEY": bool(os.getenv("OPENAI_API_KEY")),
        "OPENAI_MODEL": os.getenv("OPENAI_MODEL"),
        "HAS_OPENWEATHER_API_KEY": bool(os.getenv("OPENWEATHER_API_KEY")),
    }

@app.post("/run")
def run_task(req: TaskRequest):
    try:
        plan = make_plan(req.task)
        results = run_plan(plan)
        final = verify_and_format(req.task, plan, results)
        return final.model_dump()
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
