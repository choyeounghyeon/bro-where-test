#!/usr/bin/env python3
import json
import os
import sys

import requests
import yaml

ROLE = sys.argv[1]  # reviewer|tester|security|perf|debt|aggregator|judge
CONTEXT_JSON = sys.argv[2]
REPORTS_DIR = sys.argv[3]
MODEL_OVERRIDE = sys.argv[4] if len(sys.argv) > 4 else ""

api_key = os.environ.get("OPENAI_API_KEY")
if not api_key:
    raise SystemExit("OPENAI_API_KEY is required")

cfg = yaml.safe_load(open("agents/config.yml", "r", encoding="utf-8"))
model = MODEL_OVERRIDE or cfg["models"].get(ROLE)
if not model:
    raise SystemExit(f"model not configured for role: {ROLE}")

provider = cfg.get("provider", "openai")
if provider != "openai":
    raise SystemExit(f"unsupported provider: {provider}")

prompt = open(f"agents/prompts/{ROLE}.md", "r", encoding="utf-8").read()
ctx = json.load(open(CONTEXT_JSON, "r", encoding="utf-8"))
user_content = json.dumps(ctx, ensure_ascii=False)

payload = {
    "model": model,
    "messages": [
        {"role": "system", "content": prompt},
        {"role": "user", "content": user_content},
    ],
    "response_format": {"type": "json_object"},
    "temperature": 0,
}

resp = requests.post(
    "https://api.openai.com/v1/chat/completions",
    headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    json=payload,
    timeout=180,
)
resp.raise_for_status()

data = resp.json()
content = data["choices"][0]["message"]["content"]
parsed = json.loads(content)

os.makedirs(REPORTS_DIR, exist_ok=True)
out_path = os.path.join(REPORTS_DIR, f"{ROLE}.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(parsed, f, ensure_ascii=False, indent=2)

print(out_path)
