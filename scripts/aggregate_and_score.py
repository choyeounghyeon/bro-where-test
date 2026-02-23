#!/usr/bin/env python3
import json
import os
import subprocess
import sys

CONTEXT_JSON = sys.argv[1]
REPORTS_JSON = sys.argv[2]  # merged agent reports json file
OUT_DIR = sys.argv[3]
OPTIONAL_RATINGS = sys.argv[4] if len(sys.argv) > 4 else ""

os.makedirs(OUT_DIR, exist_ok=True)
reports = json.load(open(REPORTS_JSON, "r", encoding="utf-8"))
ctx = json.load(open(CONTEXT_JSON, "r", encoding="utf-8"))
ctx["agent_reports"] = reports

if OPTIONAL_RATINGS and os.path.exists(OPTIONAL_RATINGS):
    ctx["arena_ratings"] = json.load(open(OPTIONAL_RATINGS, "r", encoding="utf-8"))

tmp = os.path.join(OUT_DIR, "agg_input.json")
with open(tmp, "w", encoding="utf-8") as f:
    json.dump(ctx, f, ensure_ascii=False)

subprocess.check_call(["python3", "scripts/run_agent.py", "aggregator", tmp, OUT_DIR])
agg = json.load(open(os.path.join(OUT_DIR, "aggregator.json"), "r", encoding="utf-8"))

with open(os.path.join(OUT_DIR, "pr_comment.md"), "w", encoding="utf-8") as f:
    f.write(agg["comment_markdown"])

with open(os.path.join(OUT_DIR, "pr_score.json"), "w", encoding="utf-8") as f:
    json.dump(agg["score"], f, ensure_ascii=False, indent=2)

ratings = agg.get("agent_ratings", {})
if OPTIONAL_RATINGS and os.path.exists(OPTIONAL_RATINGS):
    arena = json.load(open(OPTIONAL_RATINGS, "r", encoding="utf-8"))
    for role, val in arena.items():
        ratings.setdefault(role, {})
        ratings[role].update({k: v for k, v in val.items() if k in ("winner", "model")})

with open(os.path.join(OUT_DIR, "agent_ratings.json"), "w", encoding="utf-8") as f:
    json.dump(ratings, f, ensure_ascii=False, indent=2)
