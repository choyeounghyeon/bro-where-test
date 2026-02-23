#!/usr/bin/env python3
import json

import yaml

cfg = yaml.safe_load(open("agents/config.yml", "r", encoding="utf-8"))
policy = cfg["agent_eval"]
window = int(policy["window_prs"])
min_avg = float(policy["min_avg_score"])
max_fp = float(policy["max_false_positive"])

rows = []
try:
    with open("metrics/pr_scores.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            rows.append(json.loads(line))
except FileNotFoundError:
    print("no metrics yet")
    raise SystemExit(0)

rows = rows[-window:]
if not rows:
    print("no rows")
    raise SystemExit(0)

# avg across roles
sum_use, sum_fp, n = 0.0, 0.0, 0
for r in rows:
    ar = r.get("agent_ratings", {})
    for role, v in ar.items():
        if isinstance(v, dict) and "usefulness" in v:
            sum_use += float(v.get("usefulness", 0.0))
            sum_fp += float(v.get("false_positive", 0.0))
            n += 1

if n == 0:
    print("no agent ratings")
    raise SystemExit(0)

avg_use = sum_use / n
avg_fp = sum_fp / n

print(json.dumps({"window": window, "avg_usefulness": avg_use, "avg_false_positive": avg_fp}, indent=2))

bad = (avg_use < min_avg) or (avg_fp > max_fp)
if bad:
    print("EVAL_FAIL")
    raise SystemExit(2)

print("EVAL_OK")
