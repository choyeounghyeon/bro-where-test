#!/usr/bin/env python3
import json
import os
import sys
import requests
import yaml

repo = os.environ["GITHUB_REPOSITORY"]
pr_number = os.environ["PR_NUMBER"]
token = os.environ["GITHUB_TOKEN"]
comment_path = sys.argv[1]

cfg = yaml.safe_load(open("agents/config.yml", "r", encoding="utf-8"))
marker = cfg.get("comment", {}).get("one_comment_header", "<!-- BWT_AI_OS_COMMENT -->")
body = open(comment_path, "r", encoding="utf-8").read()
if marker not in body:
    body = f"{marker}\n\n{body}"

owner, repo_name = repo.split("/", 1)
headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
}
base = f"https://api.github.com/repos/{owner}/{repo_name}"

comments = requests.get(
    f"{base}/issues/{pr_number}/comments",
    headers=headers,
    timeout=30,
)
comments.raise_for_status()
existing = None
for c in comments.json():
    if marker in (c.get("body") or ""):
        existing = c
        break

if existing:
    r = requests.patch(
        f"{base}/issues/comments/{existing['id']}",
        headers=headers,
        data=json.dumps({"body": body}),
        timeout=30,
    )
    r.raise_for_status()
    print("updated")
else:
    r = requests.post(
        f"{base}/issues/{pr_number}/comments",
        headers=headers,
        data=json.dumps({"body": body}),
        timeout=30,
    )
    r.raise_for_status()
    print("created")
