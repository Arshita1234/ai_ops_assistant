import os
import requests
from typing import Dict, Any

GITHUB_API = "https://api.github.com"

def search_repos(query: str, top_k: int = 5) -> Dict[str, Any]:
    headers = {"Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    params = {"q": query, "per_page": top_k, "sort": "stars", "order": "desc"}
    r = requests.get(f"{GITHUB_API}/search/repositories", headers=headers, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()

    items = []
    for it in data.get("items", []):
        items.append({
            "full_name": it.get("full_name"),
            "html_url": it.get("html_url"),
            "description": it.get("description"),
            "stargazers_count": it.get("stargazers_count"),
            "language": it.get("language"),
            "updated_at": it.get("updated_at"),
        })

    return {"query": query, "top_k": top_k, "repositories": items}
