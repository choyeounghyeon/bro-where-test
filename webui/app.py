#!/usr/bin/env python3
import html
import json
import os
import re
import subprocess
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
AGENTS_CONFIG = ROOT / "agents" / "config.yml"
PROMPTS_DIR = ROOT / "agents" / "prompts"
WORKFLOWS_DIR = ROOT / ".github" / "workflows"
METRICS_FILE = ROOT / "metrics" / "pr_scores.jsonl"
STYLE_FILE = ROOT / "webui" / "static" / "style.css"

SAFE_COMMANDS = {
    "lint-python": ["python3", "-m", "py_compile", "webui/app.py", "scripts/get_pr_context.py", "scripts/run_agent.py", "scripts/aggregate_and_score.py", "scripts/eval_agents.py"],
    "eval-agents": ["python3", "scripts/eval_agents.py"],
    "context-sample": ["python3", "scripts/get_pr_context.py"],
    "show-head": ["git", "log", "--oneline", "-n", "8"],
    "show-status": ["git", "status", "--short"],
    "validate-shell": ["bash", "-n", "scripts/get_pr_diff.sh"],
}

ALLOWED_BROWSE_ROOTS = [
    ROOT / "agents",
    ROOT / "scripts",
    ROOT / "memory",
    ROOT / ".github" / "workflows",
    ROOT / "webui",
    ROOT,
]


def sh(cmd, env=None):
    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, env=env)
    out = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
    return proc.returncode, out.strip()


def load_text(path: Path, default=""):
    return path.read_text(encoding="utf-8") if path.exists() else default


def save_text(path: Path, value: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8")


def list_prompts():
    return sorted(p.stem for p in PROMPTS_DIR.glob("*.md"))


def list_workflows():
    return sorted(p.name for p in WORKFLOWS_DIR.glob("*.yml"))


def list_scripts():
    return sorted(p.name for p in (ROOT / "scripts").glob("*"))


def parse_models(raw_yaml):
    models = []
    in_models = False
    for line in raw_yaml.splitlines():
        if re.match(r"^models:\s*$", line):
            in_models = True
            continue
        if in_models:
            if not line.startswith("  "):
                break
            m = re.match(r"^\s{2}([a-zA-Z0-9_]+):\s*(.+)$", line)
            if m:
                models.append((m.group(1), m.group(2).strip()))
    return models


def rotate_models(raw_yaml):
    rows = raw_yaml.splitlines()
    cands = []
    in_cands = False
    for ln in rows:
        if re.match(r"^model_candidates:\s*$", ln):
            in_cands = True
            continue
        if in_cands:
            if not ln.startswith("  - "):
                break
            cands.append(ln.split("-", 1)[1].strip())
    if not cands:
        return raw_yaml

    def next_model(cur):
        if cur in cands:
            return cands[(cands.index(cur) + 1) % len(cands)]
        return cands[0]

    out = []
    in_models = False
    for ln in rows:
        if re.match(r"^models:\s*$", ln):
            in_models = True
            out.append(ln)
            continue
        if in_models and not ln.startswith("  "):
            in_models = False

        if in_models:
            m = re.match(r"^(\s{2}[a-zA-Z0-9_]+:\s*)(.+)$", ln)
            if m and not m.group(1).strip().startswith("aggregator"):
                out.append(m.group(1) + next_model(m.group(2).strip()))
            else:
                out.append(ln)
        else:
            out.append(ln)

    return "\n".join(out) + ("\n" if raw_yaml.endswith("\n") else "")


def load_metrics(limit=500):
    if not METRICS_FILE.exists():
        return []
    rows = []
    for line in METRICS_FILE.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return rows[-limit:]


def metrics_summary(rows):
    if not rows:
        return {"count": 0, "avg_total": 0, "min_total": 0, "max_total": 0}
    totals = [r.get("score", {}).get("total", 0) for r in rows]
    return {
        "count": len(rows),
        "avg_total": round(sum(totals) / len(totals), 2),
        "min_total": min(totals),
        "max_total": max(totals),
    }


def subscore_averages(rows):
    keys = ["plan_context", "testing", "security", "perf", "complexity", "manual_compliance", "design"]
    sums = {k: 0.0 for k in keys}
    n = 0
    for r in rows:
        subs = r.get("score", {}).get("subscores", {})
        if subs:
            n += 1
            for k in keys:
                sums[k] += float(subs.get(k, 0))
    if n == 0:
        return {k: 0 for k in keys}
    return {k: round(v / n, 2) for k, v in sums.items()}


def append_demo_metric_row():
    row = {
        "ts": datetime.utcnow().isoformat() + "Z",
        "pr": 999999,
        "author": "demo",
        "sha": "demo",
        "run_id": "demo",
        "model": "demo",
        "score": {
            "total": 80,
            "subscores": {
                "plan_context": 80,
                "testing": 82,
                "security": 79,
                "perf": 78,
                "complexity": 80,
                "manual_compliance": 81,
                "design": 80,
            },
        },
        "agent_ratings": {
            "reviewer": {"usefulness": 0.8, "false_positive": 0.1},
            "tester": {"usefulness": 0.8, "false_positive": 0.1},
            "security": {"usefulness": 0.8, "false_positive": 0.1},
            "perf": {"usefulness": 0.8, "false_positive": 0.1},
            "debt": {"usefulness": 0.8, "false_positive": 0.1},
        },
    }
    METRICS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with METRICS_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def collect_repo_files(limit=500):
    files = []
    for base in [ROOT / "agents", ROOT / "scripts", ROOT / "memory", ROOT / "webui", ROOT / ".github" / "workflows"]:
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if p.is_file():
                try:
                    rel = p.relative_to(ROOT).as_posix()
                except ValueError:
                    continue
                files.append(rel)
                if len(files) >= limit:
                    return files
    return files


def safe_read_repo_file(rel_path):
    rel = Path(rel_path)
    if rel.is_absolute() or ".." in rel.parts:
        return None, "invalid path"
    p = (ROOT / rel).resolve()
    if not p.exists() or not p.is_file():
        return None, "not found"
    if not any(str(p).startswith(str(root.resolve())) for root in ALLOWED_BROWSE_ROOTS):
        return None, "out of allowed scope"
    return p.read_text(encoding="utf-8", errors="replace"), ""


def nav_html():
    return """
    <header class='topbar'>
      <div class='brand'>BWT Headless Console</div>
      <nav>
        <a href='/'>overview</a>
        <a href='/pipeline'>pipeline</a>
        <a href='/prompts'>prompts</a>
        <a href='/config'>config</a>
        <a href='/metrics'>metrics</a>
        <a href='/workflows'>workflows</a>
        <a href='/files'>files</a>
        <a href='/ops'>ops</a>
        <a href='/cli'>cli</a>
      </nav>
    </header>
    """


def page(title, body, extra_script=""):
    return f"""<!doctype html>
<html>
<head>
  <meta charset='utf-8'>
  <meta name='viewport' content='width=device-width, initial-scale=1'>
  <title>{title}</title>
  <link rel='stylesheet' href='/static/style.css'>
</head>
<body>
  {nav_html()}
  <main class='page'>{body}</main>
  {extra_script}
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def send_html(self, content, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(content.encode("utf-8"))

    def send_json(self, payload, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"))

    def read_form(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        return {k: v[0] for k, v in parse_qs(body).items()}

    def redirect(self, url):
        self.send_response(303)
        self.send_header("Location", url)
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path == "/static/style.css":
            self.send_response(200)
            self.send_header("Content-Type", "text/css")
            self.end_headers()
            self.wfile.write(STYLE_FILE.read_bytes())
            return

        if path == "/api/health":
            self.send_json(
                {
                    "ok": True,
                    "time": datetime.utcnow().isoformat() + "Z",
                    "prompts": list_prompts(),
                    "workflows": list_workflows(),
                    "scripts": list_scripts(),
                    "metrics_file": str(METRICS_FILE),
                }
            )
            return

        if path == "/api/summary":
            rows = load_metrics()
            self.send_json(
                {
                    "summary": metrics_summary(rows),
                    "subscores_avg": subscore_averages(rows),
                    "counts": {
                        "prompts": len(list_prompts()),
                        "workflows": len(list_workflows()),
                        "scripts": len(list_scripts()),
                        "repo_files_indexed": len(collect_repo_files()),
                    },
                }
            )
            return

        if path == "/api/metrics":
            rows = load_metrics()
            self.send_json(
                {
                    "labels": [r.get("pr") for r in rows],
                    "totals": [r.get("score", {}).get("total", 0) for r in rows],
                    "subscores_avg": subscore_averages(rows),
                }
            )
            return

        if path == "/api/config":
            raw = load_text(AGENTS_CONFIG)
            self.send_json({"models": parse_models(raw), "raw": raw})
            return

        if path == "/api/prompts":
            roles = list_prompts()
            self.send_json({r: load_text(PROMPTS_DIR / f"{r}.md") for r in roles})
            return

        if path == "/api/workflows":
            self.send_json({name: load_text(WORKFLOWS_DIR / name) for name in list_workflows()})
            return

        if path == "/api/files":
            q = qs.get("q", [""])[0].lower().strip()
            files = collect_repo_files(limit=1200)
            if q:
                files = [f for f in files if q in f.lower()]
            self.send_json({"files": files})
            return

        if path == "/api/file":
            rel = qs.get("path", [""])[0]
            content, err = safe_read_repo_file(rel)
            if err:
                self.send_json({"error": err}, status=400)
            else:
                self.send_json({"path": rel, "content": content})
            return

        if path == "/":
            raw = load_text(AGENTS_CONFIG)
            models = "".join([f"<li><span>{html.escape(k)}</span><code>{html.escape(v)}</code></li>" for k, v in parse_models(raw)])
            rows = load_metrics()
            summary = metrics_summary(rows)
            subs = subscore_averages(rows)
            subs_html = "".join([f"<div><span>{k}</span><b>{v}</b></div>" for k, v in subs.items()])
            counts = {
                "prompts": len(list_prompts()),
                "workflows": len(list_workflows()),
                "scripts": len(list_scripts()),
                "files": len(collect_repo_files()),
            }
            body = f"""
            <section class='card'>
              <h1>Overview</h1>
              <p class='muted'>Expanded headless console with maximum practical built-in operations.</p>
              <div class='stats'>
                <div><span>records</span><b>{summary['count']}</b></div>
                <div><span>avg</span><b>{summary['avg_total']}</b></div>
                <div><span>min</span><b>{summary['min_total']}</b></div>
                <div><span>max</span><b>{summary['max_total']}</b></div>
              </div>
            </section>
            <section class='card'>
              <h2>Repository counters</h2>
              <div class='stats'>
                <div><span>prompts</span><b>{counts['prompts']}</b></div>
                <div><span>workflows</span><b>{counts['workflows']}</b></div>
                <div><span>scripts</span><b>{counts['scripts']}</b></div>
                <div><span>indexed files</span><b>{counts['files']}</b></div>
              </div>
            </section>
            <section class='card'>
              <h2>Subscore averages</h2>
              <div class='stats stats-7'>{subs_html}</div>
            </section>
            <section class='card'>
              <h2>Model map</h2>
              <ul class='model-list'>{models}</ul>
            </section>
            <section class='card row-actions'>
              <a class='btn' href='/pipeline'>run pipeline</a>
              <a class='btn' href='/prompts'>edit prompts</a>
              <a class='btn' href='/config'>edit config</a>
              <a class='btn' href='/metrics'>metrics dashboard</a>
              <a class='btn' href='/files'>file browser</a>
              <a class='btn' href='/ops'>ops center</a>
              <a class='btn' href='/cli'>safe cli</a>
            </section>
            """
            self.send_html(page("Overview", body))
            return

        if path == "/pipeline":
            body = """
            <section class='card'>
              <h1>Pipeline</h1>
              <p class='muted'>Run context generation, lint, and eval directly from one screen.</p>
              <form method='post' class='stack'>
                <div class='grid2'><input name='pr_number' value='9001'><input name='pr_title' value='headless max detail run'></div>
                <textarea name='pr_body' rows='7'>What / Why / How / Verification / Risk</textarea>
                <div class='grid2'><input name='base_ref' value='origin/main'><input name='head_ref' value='HEAD'></div>
                <div class='row-actions'>
                  <button class='btn' type='submit' name='action' value='context'>run context</button>
                  <button class='btn' type='submit' name='action' value='lint'>quick lint</button>
                  <button class='btn' type='submit' name='action' value='eval'>eval agents</button>
                </div>
              </form>
            </section>
            """
            self.send_html(page("Pipeline", body))
            return

        if path == "/prompts":
            roles = list_prompts()
            role = qs.get("role", [roles[0] if roles else ""])[0]
            q = qs.get("q", [""])[0].lower().strip()
            filtered = [r for r in roles if q in r.lower()]
            tabs = "".join([f"<a class='tab {'active' if r == role else ''}' href='/prompts?role={r}&q={html.escape(q)}'>{r}</a>" for r in filtered])
            content = load_text(PROMPTS_DIR / f"{role}.md") if role else ""
            body = f"""
            <section class='card'>
              <h1>Prompts</h1>
              <form method='get' class='row-actions'>
                <input name='q' placeholder='search role' value='{html.escape(q)}'>
                <button class='btn'>filter</button>
              </form>
              <div class='tabs'>{tabs}</div>
              <form method='post' class='stack'>
                <input type='hidden' name='role' value='{html.escape(role)}'>
                <textarea name='body' rows='24'>{html.escape(content)}</textarea>
                <div class='row-actions'>
                  <button class='btn' name='save' value='1'>save</button>
                  <button class='btn' name='reset' value='1'>reset empty</button>
                </div>
              </form>
            </section>
            """
            self.send_html(page("Prompts", body))
            return

        if path == "/config":
            raw = load_text(AGENTS_CONFIG)
            models = parse_models(raw)
            rows = "".join([f"<tr><td>{html.escape(r)}</td><td>{html.escape(m)}</td></tr>" for r, m in models])
            body = f"""
            <section class='card'>
              <h1>Config</h1>
              <div class='row-actions'>
                <form method='post'><button class='btn' name='action' value='rotate'>rotate models</button></form>
              </div>
              <table class='table'>
                <thead><tr><th>role</th><th>model</th></tr></thead>
                <tbody>{rows}</tbody>
              </table>
              <form method='post' class='stack'>
                <textarea name='config' rows='28'>{html.escape(raw)}</textarea>
                <button class='btn' name='action' value='save'>save config</button>
              </form>
            </section>
            """
            self.send_html(page("Config", body))
            return

        if path == "/metrics":
            rows = load_metrics(limit=140)
            summary = metrics_summary(rows)
            latest = rows[-25:]
            latest_dump = html.escape(json.dumps(latest, ensure_ascii=False, indent=2))
            table_rows = "".join([f"<tr><td>{r.get('pr')}</td><td>{r.get('author','')}</td><td>{r.get('score',{}).get('total',0)}</td><td>{r.get('ts','')}</td></tr>" for r in reversed(latest)])
            body = f"""
            <section class='card'>
              <h1>Metrics</h1>
              <p class='muted'>count {summary['count']} / avg {summary['avg_total']} / min {summary['min_total']} / max {summary['max_total']}</p>
              <canvas id='chart' height='90'></canvas>
            </section>
            <section class='card'>
              <h2>Recent PR scores</h2>
              <table class='table'><thead><tr><th>pr</th><th>author</th><th>score</th><th>ts</th></tr></thead><tbody>{table_rows}</tbody></table>
            </section>
            <section class='card'>
              <h2>Recent JSON</h2>
              <pre>{latest_dump}</pre>
            </section>
            """
            script = """
            <script src='https://cdn.jsdelivr.net/npm/chart.js'></script>
            <script>
            fetch('/api/metrics').then(r=>r.json()).then(data=>{
              new Chart(document.getElementById('chart'), {
                type:'line',
                data:{labels:data.labels,datasets:[{label:'score',data:data.totals,borderColor:'#111827',backgroundColor:'rgba(17,24,39,.08)',fill:true,tension:.2}]},
                options:{plugins:{legend:{display:false}},scales:{x:{ticks:{color:'#6b7280'}},y:{ticks:{color:'#6b7280'}}}}
              });
            });
            </script>
            """
            self.send_html(page("Metrics", body, extra_script=script))
            return

        if path == "/workflows":
            cards = []
            for name in list_workflows():
                cards.append(f"<section class='card'><h2>{name}</h2><pre>{html.escape(load_text(WORKFLOWS_DIR / name))}</pre></section>")
            self.send_html(page("Workflows", "".join(cards)))
            return

        if path == "/files":
            q = qs.get("q", [""])[0].strip().lower()
            selected = qs.get("path", [""])[0]
            files = collect_repo_files(limit=1200)
            if q:
                files = [f for f in files if q in f.lower()]
            file_items = "".join([f"<li><a href='/files?path={html.escape(f)}&q={html.escape(q)}'>{html.escape(f)}</a></li>" for f in files[:250]])
            content, err = ("", "")
            if selected:
                content, err = safe_read_repo_file(selected)
            preview = f"<pre>{html.escape(content or err or 'Select a file')}</pre>"
            body = f"""
            <section class='card'>
              <h1>File browser</h1>
              <form method='get' class='row-actions'>
                <input name='q' placeholder='search path' value='{html.escape(q)}'>
                <button class='btn'>filter</button>
              </form>
              <div class='grid2'>
                <div><ul class='model-list'>{file_items}</ul></div>
                <div>{preview}</div>
              </div>
            </section>
            """
            self.send_html(page("Files", body))
            return

        if path == "/ops":
            body = """
            <section class='card'>
              <h1>Ops center</h1>
              <p class='muted'>One-click utility actions for local maintenance and validation.</p>
              <form method='post' class='row-actions'>
                <button class='btn' name='action' value='validate'>validate all</button>
                <button class='btn' name='action' value='append-demo-metric'>append demo metric</button>
                <button class='btn' name='action' value='snapshot'>git snapshot</button>
              </form>
            </section>
            """
            self.send_html(page("Ops", body))
            return

        if path == "/cli":
            items = "".join([f"<option value='{k}'>{k}</option>" for k in SAFE_COMMANDS])
            allowed = "".join([f"<li><span>{k}</span><code>{' '.join(v)}</code></li>" for k, v in SAFE_COMMANDS.items()])
            body = f"""
            <section class='card'>
              <h1>CLI Runner (safe allowlist)</h1>
              <p class='muted'>Execute predefined safe commands from UI.</p>
              <form method='post' class='row-actions'>
                <select name='cmd'>{items}</select>
                <button class='btn'>run</button>
              </form>
              <ul class='model-list'>{allowed}</ul>
            </section>
            """
            self.send_html(page("CLI", body))
            return

        self.send_html(page("404", "<section class='card'><h1>404</h1></section>"), status=404)

    def do_POST(self):
        path = urlparse(self.path).path
        form = self.read_form()

        if path == "/config":
            action = form.get("action")
            if action == "rotate":
                save_text(AGENTS_CONFIG, rotate_models(load_text(AGENTS_CONFIG)))
                self.redirect("/config")
                return
            save_text(AGENTS_CONFIG, form.get("config", ""))
            self.redirect("/config")
            return

        if path == "/prompts":
            role = form.get("role", "")
            if role:
                save_text(PROMPTS_DIR / f"{role}.md", "" if form.get("reset") else form.get("body", ""))
            self.redirect(f"/prompts?role={role}")
            return

        if path == "/pipeline":
            action = form.get("action", "context")
            if action == "lint":
                rc, out = sh(SAFE_COMMANDS["lint-python"])
            elif action == "eval":
                rc, out = sh(SAFE_COMMANDS["eval-agents"])
            else:
                env = os.environ.copy()
                env["PR_TITLE"] = form.get("pr_title", "")
                env["PR_BODY"] = form.get("pr_body", "")
                env["PR_NUMBER"] = form.get("pr_number", "9999")
                env["BASE_REF"] = form.get("base_ref", "origin/main")
                env["HEAD_REF"] = form.get("head_ref", "HEAD")
                rc, out = sh(["python3", "scripts/get_pr_context.py"], env=env)
            body = f"""
            <section class='card'>
              <h1>Pipeline result <span class='badge {'ok' if rc == 0 else 'bad'}'>{'ok' if rc == 0 else 'error'}</span></h1>
              <pre>{html.escape(out or '(no output)')}</pre>
              <a class='btn' href='/pipeline'>back</a>
            </section>
            """
            self.send_html(page("Pipeline result", body))
            return

        if path == "/ops":
            action = form.get("action", "")
            if action == "validate":
                rc1, o1 = sh(SAFE_COMMANDS["lint-python"])
                rc2, o2 = sh(SAFE_COMMANDS["validate-shell"])
                rc3, o3 = sh(["ruby", "-e", "require 'yaml'; Dir['.github/workflows/*.yml','agents/*.yml','memory/cards/*.yml'].each{|f| YAML.load_file(f)}; puts 'yaml ok'"])
                rc = 0 if (rc1 == 0 and rc2 == 0 and rc3 == 0) else 1
                out = f"[lint-python]\n{o1}\n\n[validate-shell]\n{o2}\n\n[validate-yaml]\n{o3}"
            elif action == "append-demo-metric":
                append_demo_metric_row()
                rc, out = 0, "demo metric row appended"
            else:
                r1, o1 = sh(SAFE_COMMANDS["show-status"])
                r2, o2 = sh(SAFE_COMMANDS["show-head"])
                rc = 0 if (r1 == 0 and r2 == 0) else 1
                out = f"[git status]\n{o1}\n\n[git log]\n{o2}"
            body = f"""
            <section class='card'>
              <h1>Ops result <span class='badge {'ok' if rc == 0 else 'bad'}'>{'ok' if rc == 0 else 'error'}</span></h1>
              <pre>{html.escape(out)}</pre>
              <a class='btn' href='/ops'>back</a>
            </section>
            """
            self.send_html(page("Ops result", body))
            return

        if path == "/cli":
            key = form.get("cmd", "")
            if key in SAFE_COMMANDS:
                rc, out = sh(SAFE_COMMANDS[key])
                body = f"""
                <section class='card'>
                  <h1>CLI result <span class='badge {'ok' if rc == 0 else 'bad'}'>{'ok' if rc == 0 else 'error'}</span></h1>
                  <p class='muted'>command: <code>{html.escape(' '.join(SAFE_COMMANDS[key]))}</code></p>
                  <pre>{html.escape(out or '(no output)')}</pre>
                  <a class='btn' href='/cli'>back</a>
                </section>
                """
                self.send_html(page("CLI result", body))
                return
            self.redirect("/cli")
            return

        self.send_html(page("404", "<section class='card'><h1>404</h1></section>"), status=404)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
