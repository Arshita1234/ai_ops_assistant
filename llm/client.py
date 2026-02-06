import os
from openai import OpenAI

def get_provider() -> str:
    return os.getenv("LLM_PROVIDER", "openai").lower()

def get_model() -> str:
    return os.getenv("OPENAI_MODEL", "gpt-4o-mini")

def get_openai_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing OPENAI_API_KEY in environment.")
    return OpenAI(api_key=api_key)
