#!/bin/bash
# 
# get_pr_diff.sh - Extract changed files from PR diff
# Usage: ./get_pr_diff.sh [base_ref] [head_ref]
#

set -euo pipefail

BASE_REF="${1:-origin/main}"
HEAD_REF="${2:-HEAD}"

echo "🔍 Detecting changed files between ${BASE_REF} and ${HEAD_REF}"
echo ""

# Get list of changed files
CHANGED_FILES=$(git diff --name-only "${BASE_REF}...${HEAD_REF}" 2>/dev/null || echo "")

if [ -z "$CHANGED_FILES" ]; then
    echo "⚠️  No changed files detected"
    exit 0
fi

echo "📝 Changed files:"
echo "$CHANGED_FILES"
echo ""

# Categorize files by type
CPP_FILES=$(echo "$CHANGED_FILES" | grep -E '\.(cpp|cc|cxx|h|hpp|hxx|mlir|td)$' || true)
CMAKE_FILES=$(echo "$CHANGED_FILES" | grep -E '(CMakeLists\.txt|\.cmake)$' || true)
JS_TS_FILES=$(echo "$CHANGED_FILES" | grep -E '\.(js|jsx|ts|tsx|mjs|cjs)|package\.json$' || true)
PYTHON_FILES=$(echo "$CHANGED_FILES" | grep -E '\.py$' || true)
PERF_SENSITIVE=$(echo "$CHANGED_FILES" | grep -E '(benchmark|perf|performance|opt|optimization)' || true)

# Export for GitHub Actions
if [ -n "${GITHUB_OUTPUT:-}" ]; then
    {
        echo "changed_files<<EOF"
        echo "$CHANGED_FILES"
        echo "EOF"
        echo "has_cpp=$([ -n "$CPP_FILES" ] && echo 'true' || echo 'false')"
        echo "has_cmake=$([ -n "$CMAKE_FILES" ] && echo 'true' || echo 'false')"
        echo "has_js_ts=$([ -n "$JS_TS_FILES" ] && echo 'true' || echo 'false')"
        echo "has_python=$([ -n "$PYTHON_FILES" ] && echo 'true' || echo 'false')"
        echo "has_perf=$([ -n "$PERF_SENSITIVE" ] && echo 'true' || echo 'false')"
    } >> "$GITHUB_OUTPUT"
fi

# Display categorization
echo "📊 File categorization:"
echo ""

if [ -n "$CPP_FILES" ]; then
    echo "C++/MLIR files:"
    echo "$CPP_FILES" | sed 's/^/  • /'
    echo ""
fi

if [ -n "$CMAKE_FILES" ]; then
    echo "CMake files:"
    echo "$CMAKE_FILES" | sed 's/^/  • /'
    echo ""
fi

if [ -n "$JS_TS_FILES" ]; then
    echo "JavaScript/TypeScript files:"
    echo "$JS_TS_FILES" | sed 's/^/  • /'
    echo ""
fi

if [ -n "$PYTHON_FILES" ]; then
    echo "Python files:"
    echo "$PYTHON_FILES" | sed 's/^/  • /'
    echo ""
fi

if [ -n "$PERF_SENSITIVE" ]; then
    echo "⚡ Performance-sensitive files:"
    echo "$PERF_SENSITIVE" | sed 's/^/  • /'
    echo ""
fi

echo "✅ File detection complete"
