#!/usr/bin/env python3
import datetime
import json
import os

score_path = os.environ["SCORE_JSON"]
ratings_path = os.environ["RATINGS_JSON"]
pr_number = os.environ["PR_NUMBER"]
author = os.environ.get("PR_AUTHOR", "")
sha = os.environ.get("GITHUB_SHA", "")
run_id = os.environ.get("GITHUB_RUN_ID", "")
model = os.environ.get("AGG_MODEL", "")

score = json.load(open(score_path, "r", encoding="utf-8"))
ratings = json.load(open(ratings_path, "r", encoding="utf-8"))

row = {
    "ts": datetime.datetime.utcnow().isoformat() + "Z",
    "pr": int(pr_number),
    "author": author,
    "sha": sha,
    "run_id": run_id,
    "model": model,
    "score": score,
    "agent_ratings": ratings,
}

os.makedirs("metrics", exist_ok=True)
with open("metrics/pr_scores.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps(row, ensure_ascii=False) + "\n")

print("metrics/pr_scores.jsonl appended")
