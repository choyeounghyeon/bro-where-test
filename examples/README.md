# Example PR Descriptions

This directory contains example PR descriptions that demonstrate the quality gate system.

## ✅ Good PR Example

See [good_pr_example.md](good_pr_example.md) for a PR that passes all quality gates.

## ❌ Bad PR Example

See [bad_pr_example.md](bad_pr_example.md) for a PR that fails quality gates and why.

## Testing Locally

You can test these examples locally:

```bash
# Test a good PR
python3 scripts/pr_check_body.py examples/good_pr_example.md

# Test a bad PR (should fail)
python3 scripts/pr_check_body.py examples/bad_pr_example.md
```
