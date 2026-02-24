#!/usr/bin/env bash
set -euo pipefail

BASE_REF="${1:-origin/main}"
HEAD_REF="${2:-HEAD}"
MAX_LINES="${MAX_DIFF_LINES:-1200}"

if ! git rev-parse --verify "$BASE_REF" >/dev/null 2>&1; then
  echo "Base ref '$BASE_REF' not found; using HEAD~1" >&2
  BASE_REF="HEAD~1"
fi

git diff --unified=3 "$BASE_REF...$HEAD_REF" | head -n "$MAX_LINES"
