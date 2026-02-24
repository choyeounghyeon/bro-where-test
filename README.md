# bro-where-test

BWT(BroWhereTest) v1 beta repo for **PR Engineering OS** experiments.

## What is included
- Deterministic layer (existing `pr-gates` expected in org setup).
- Multi-agent AI review stack (`reviewer/tester/security/perf/debt`).
- Agent Arena (A/B candidates + `judge` winner selection).
- Aggregator that posts **ONE COMMENT ONLY** (upsert, not spam).
- PR quality scoring + metrics history append (`metrics/pr_scores.jsonl`).
- Nightly regression eval with model-rotation PR automation.
- Context God Layer basics via memory cards (`memory/cards/*`).

## Secrets
- `OPENAI_API_KEY` is required for internal PR AI execution.
- Fork PRs run in restricted mode without secret-backed AI calls.

## Local script overview
- `scripts/get_pr_context.py` : build normalized PR context + memory cards.
- `scripts/run_arena.py` : run A/B role candidates and judge winner reports.
- `scripts/aggregate_and_score.py` : aggregator comment + score + ratings output.
- `scripts/upsert_pr_comment.py` : upsert a single sticky PR comment.
- `scripts/metrics_append.py` : append long-term metrics JSONL row.
- `scripts/eval_agents.py` : evaluate recent metrics against thresholds.


## Web UI (new)
- Launch: `python3 webui/app.py`
- URL: `http://localhost:8080`
- Includes:
  - Mission dashboard (models + score snapshot)
  - Config Studio (edit `agents/config.yml`)
  - Prompt Studio (edit all `agents/prompts/*.md`)
  - Pipeline Simulator (run Context God input build)
  - Metrics page (chart + JSON rows)
  - Workflow viewer (all `.github/workflows/*.yml`)


### Web UI vibe upgrades
- Cosmic animated background + neon glass cards
- Toggleable alternate theme ("Toggle Vibe")
- Dashboard quick-actions and role pills
- Quality Nebula metrics view with smoother chart
- Pipeline quick-lint button + status badge
- Health endpoint: `/api/health`

- SD-style dark console layout (A1111-like) with prompt panes, right generate module, and control cards


### Headless UI reset
- Web UI was fully reset to a minimal, neutral headless-style design.
- No decorative themes/effects; only utility-first panels for CLI-like operations.
- If preferred, all core operations remain script-first in `scripts/`.


### Expanded Headless Console features
- Additional UI modules: `cli` safe runner, detailed metrics table, subscore averages, model map table, workflow inspector.
- Additional API endpoints: `/api/config`, `/api/prompts`, `/api/workflows`, `/api/metrics`, `/api/health`.
- Config utility: one-click model rotation based on `model_candidates`.
- Prompt utility: role filtering and reset-to-empty action.
- Pipeline utility: context build, quick lint, and eval-agents actions from one form.

- New pages: `/files` (read-only browser), `/ops` (validate/snapshot/demo-metric), `/cli` (allowlisted command runner).
- New APIs: `/api/summary`, `/api/files`, `/api/file?path=...` in addition to config/prompts/workflows/metrics/health.
- Operational extras: subscore averages, repo counters, safe file reader scope checks, richer metrics tables.
