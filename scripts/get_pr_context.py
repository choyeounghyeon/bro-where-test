#!/usr/bin/env python3
import fnmatch
import json
import os
import subprocess
from pathlib import Path


def sh(cmd):
    return subprocess.check_output(cmd, text=True).strip()


def git_ref_exists(ref):
    return subprocess.call(["git", "rev-parse", "--verify", ref], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0


def load_memory_cards(changed_files, pr_body):
    index_path = Path("memory/cards/index.yml")
    if not index_path.exists():
        return []

    try:
        import yaml  # type: ignore
    except ModuleNotFoundError:
        return []

    index = yaml.safe_load(index_path.read_text(encoding="utf-8")) or {}
    rules = index.get("rules", [])
    body_lower = (pr_body or "").lower()
    selected = []

    for rule in rules:
        path_patterns = rule.get("paths", [])
        keywords = [k.lower() for k in rule.get("keywords", [])]
        card_name = rule.get("card")

        path_hit = any(any(fnmatch.fnmatch(f, p) for p in path_patterns) for f in changed_files)
        kw_hit = any(k in body_lower for k in keywords)

        if (path_hit or kw_hit) and card_name:
            card_path = Path("memory/cards") / card_name
            if card_path.exists():
                selected.append(
                    {
                        "id": rule.get("id", card_name),
                        "card": card_name,
                        "content": card_path.read_text(encoding="utf-8"),
                    }
                )

    return selected


pr_body = os.environ.get("PR_BODY", "") or ""
base_ref = os.environ.get("BASE_REF", "origin/main")
head_ref = os.environ.get("HEAD_REF", "HEAD")
pr_number = os.environ.get("PR_NUMBER", "")
pr_title = os.environ.get("PR_TITLE", "")

if not git_ref_exists(base_ref):
    base_ref = "HEAD~1"

# Diff (토큰 폭발 방지)
diff = sh(["bash", "scripts/get_pr_diff.sh", base_ref, head_ref])
changed = sh(["git", "diff", "--name-only", f"{base_ref}...{head_ref}"])
changed_files = changed.splitlines() if changed else []
memory_cards = load_memory_cards(changed_files, pr_body)

context = {
    "pr": {"number": pr_number, "title": pr_title, "body": pr_body},
    "changed_files": changed_files,
    "diff": diff,
    "memory_cards": memory_cards,
}

print(json.dumps(context, ensure_ascii=False))
