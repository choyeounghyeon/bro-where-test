#!/usr/bin/env python3
import json
import os
import subprocess
import sys

import yaml

CONTEXT_JSON = sys.argv[1]
OUT_DIR = sys.argv[2]

cfg = yaml.safe_load(open("agents/config.yml", "r", encoding="utf-8"))
arena = cfg.get("arena", {})
roles = arena.get("roles", ["reviewer", "tester", "security", "perf", "debt"])

os.makedirs(OUT_DIR, exist_ok=True)
results = {}
ratings = {}

for role in roles:
    candidates = arena.get("candidates", {}).get(role, [cfg["models"][role]])
    if len(candidates) < 2:
        candidates = [candidates[0], candidates[0]]

    a_model, b_model = candidates[0], candidates[1]
    a_dir = os.path.join(OUT_DIR, "arena_a")
    b_dir = os.path.join(OUT_DIR, "arena_b")
    os.makedirs(a_dir, exist_ok=True)
    os.makedirs(b_dir, exist_ok=True)

    subprocess.check_call(["python3", "scripts/run_agent.py", role, CONTEXT_JSON, a_dir, a_model])
    subprocess.check_call(["python3", "scripts/run_agent.py", role, CONTEXT_JSON, b_dir, b_model])

    candidate_a = json.load(open(os.path.join(a_dir, f"{role}.json"), "r", encoding="utf-8"))
    candidate_b = json.load(open(os.path.join(b_dir, f"{role}.json"), "r", encoding="utf-8"))
    ctx = {
        "role": role,
        "context": json.load(open(CONTEXT_JSON, "r", encoding="utf-8")),
        "candidate_a": candidate_a,
        "candidate_b": candidate_b,
    }
    judge_input = os.path.join(OUT_DIR, f"judge_input_{role}.json")
    json.dump(ctx, open(judge_input, "w", encoding="utf-8"), ensure_ascii=False)
    subprocess.check_call(["python3", "scripts/run_agent.py", "judge", judge_input, OUT_DIR])
    verdict = json.load(open(os.path.join(OUT_DIR, "judge.json"), "r", encoding="utf-8"))

    winner = verdict.get("winner", "a")
    selected = candidate_a if winner == "a" else candidate_b
    results[role] = selected

    score_a = verdict.get("scores", {}).get("a", {})
    score_b = verdict.get("scores", {}).get("b", {})
    chosen = score_a if winner == "a" else score_b
    ratings[role] = {
        "usefulness": float(chosen.get("usefulness", 0.0)),
        "false_positive": float(chosen.get("false_positive", 0.0)),
        "winner": winner,
        "model": a_model if winner == "a" else b_model,
    }

json.dump(results, open(os.path.join(OUT_DIR, "agent_reports.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
json.dump(ratings, open(os.path.join(OUT_DIR, "arena_ratings.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(os.path.join(OUT_DIR, "agent_reports.json"))
