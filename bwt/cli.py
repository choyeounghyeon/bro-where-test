import json
import os
import sys
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import typer
from prompt_toolkit.application import Application
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.filters import Condition
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import Layout
from prompt_toolkit.layout.containers import ConditionalContainer, HSplit, VSplit, Window
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.output import ColorDepth
from prompt_toolkit.styles import Style
from prompt_toolkit.widgets import Frame, TextArea

try:
    import yaml
except Exception:  # pragma: no cover
    yaml = None

try:
    # Windows-only error when no real console is attached.
    from prompt_toolkit.output.win32 import NoConsoleScreenBufferError
except Exception:  # pragma: no cover
    NoConsoleScreenBufferError = None

app = typer.Typer()

CONFIG_PATH = Path("agents/config.yml")
PROMPTS_DIR = Path("agents/prompts")

MODE_NORMAL = "normal"
MODE_PICK_PROVIDER = "pick_provider"
MODE_PICK_MODEL = "pick_model"
MODE_PICK_AGENT = "pick_agent"

PICKER_MODES = {MODE_PICK_PROVIDER, MODE_PICK_MODEL, MODE_PICK_AGENT}
REQUIRED_ROLES = ("reviewer", "tester", "security", "perf", "debt")

SLASH_COMMANDS = [
    "/api",
    "/agents",
    "/help",
    "/clear",
    "/exit",
    "/quit",
]

BASE_COMMAND_HINTS = [
    ("/api", "provider/model 설정"),
    ("/agents", "agent config 동기화/검증"),
    ("/clear", "입력 초기화"),
    ("/help", "도움말 보기"),
]

AGENT_ACTION_SYNC = "Sync from agents/config.yml"
AGENT_ACTION_SAVE = "Save selected provider/model"
AGENT_ACTION_VALIDATE = "Validate agents config"
AGENT_ACTIONS = [AGENT_ACTION_SYNC, AGENT_ACTION_SAVE, AGENT_ACTION_VALIDATE]

slash_completer = WordCompleter(SLASH_COMMANDS, ignore_case=True)


@dataclass(frozen=True)
class ProviderOption:
    label: str
    provider: str
    model_api: str
    default_endpoint: str
    endpoint_env: str
    auth_env: Optional[str] = None


PROVIDER_OPTIONS = [
    ProviderOption(
        label="Cloud(OpenAI)",
        provider="openai",
        model_api="openai",
        default_endpoint="https://api.openai.com/v1",
        endpoint_env="OPENAI_BASE_URL",
        auth_env="OPENAI_API_KEY",
    ),
    ProviderOption(
        label="Cloud(Anthropic)",
        provider="anthropic",
        model_api="anthropic",
        default_endpoint="https://api.anthropic.com",
        endpoint_env="ANTHROPIC_BASE_URL",
        auth_env="ANTHROPIC_API_KEY",
    ),
    ProviderOption(
        label="Local(Ollama)",
        provider="ollama",
        model_api="ollama",
        default_endpoint="http://localhost:11434",
        endpoint_env="OLLAMA_BASE_URL",
    ),
    ProviderOption(
        label="Local(LM Studio)",
        provider="lmstudio",
        model_api="openai",
        default_endpoint="http://localhost:1234/v1",
        endpoint_env="LM_STUDIO_BASE_URL",
    ),
    ProviderOption(
        label="Local(Custom Endpoint)",
        provider="custom",
        model_api="openai",
        default_endpoint="",
        endpoint_env="BWT_CUSTOM_ENDPOINT",
        auth_env="BWT_CUSTOM_API_KEY",
    ),
]

PROVIDER_BY_LABEL = {opt.label: opt for opt in PROVIDER_OPTIONS}
PROVIDER_LABEL_BY_PROVIDER = {opt.provider: opt.label for opt in PROVIDER_OPTIONS}


@dataclass
class TuiState:
    mode: str = MODE_NORMAL
    provider: Optional[str] = None
    provider_label: Optional[str] = None
    model: Optional[str] = None
    endpoint: Optional[str] = None
    agent_profile: Optional[str] = None
    agents_ready: bool = False
    status_msg: str = "Use /api to choose provider and model."
    status_level: str = "info"
    selected_index: int = 0
    picker_items: List[str] = field(default_factory=list)
    picker_source_items: List[str] = field(default_factory=list)
    picker_title: str = "Picker"
    role_models: Dict[str, str] = field(default_factory=dict)


def display_or_not_set(value: Optional[str]) -> str:
    return value if value else "(not set)"


def normalize_endpoint(endpoint: str) -> str:
    text = endpoint.strip()
    if not text:
        return ""
    if "://" not in text:
        text = f"http://{text}"
    return text.rstrip("/")


def build_url(base: str, path: str) -> str:
    return f"{base.rstrip('/')}/{path.lstrip('/')}"


def rank_options(options: List[str], query: str) -> List[str]:
    query_text = query.strip().lower()
    if not query_text:
        return list(options)

    tokens = [token for token in query_text.replace("-", " ").replace("_", " ").split() if token]

    def score_option(option: str) -> Tuple[int, int, int, int, float]:
        option_text = option.lower()
        token_hits = sum(1 for token in tokens if token in option_text)
        return (
            1 if option_text == query_text else 0,
            1 if option_text.startswith(query_text) else 0,
            1 if query_text in option_text else 0,
            token_hits,
            SequenceMatcher(None, query_text, option_text).ratio(),
        )

    return sorted(options, key=score_option, reverse=True)


def infer_provider_from_model(model: str) -> str:
    model_text = model.lower()
    if "claude" in model_text:
        return "anthropic"
    if "gpt" in model_text or "o4" in model_text or "o3" in model_text or "codex" in model_text:
        return "openai"
    return "custom"


def parse_minimal_agents_config(text: str) -> Dict[str, Any]:
    config: Dict[str, Any] = {}
    models: Dict[str, str] = {}
    in_models = False

    for raw_line in text.splitlines():
        line = raw_line.split("#", 1)[0].rstrip()
        if not line.strip():
            continue

        indent = len(raw_line) - len(raw_line.lstrip(" "))
        stripped = line.strip()

        if indent == 0:
            in_models = False
            if ":" not in stripped:
                continue
            key, value = stripped.split(":", 1)
            key = key.strip()
            value = value.strip()
            if key == "models":
                in_models = True
                continue
            if value:
                config[key] = value
            continue

        if in_models and ":" in stripped:
            role, model = stripped.split(":", 1)
            role = role.strip()
            model = model.strip()
            if role and model:
                models[role] = model

    if models:
        config["models"] = models
    return config


def load_agents_config() -> Dict[str, Any]:
    if not CONFIG_PATH.exists():
        return {}

    raw_text = CONFIG_PATH.read_text(encoding="utf-8")
    if yaml is None:
        return parse_minimal_agents_config(raw_text)

    try:
        data = yaml.safe_load(raw_text) or {}
    except Exception:
        return parse_minimal_agents_config(raw_text)
    return data if isinstance(data, dict) else parse_minimal_agents_config(raw_text)


def save_agents_config(config: Dict[str, Any]) -> bool:
    if yaml is None:
        return False

    try:
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_PATH.write_text(
            yaml.safe_dump(config, sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )
    except Exception:
        return False
    return True


def sync_state_from_config(state: TuiState) -> None:
    config = load_agents_config()
    role_models: Dict[str, str] = {}
    models = config.get("models")
    if isinstance(models, dict):
        for role, model in models.items():
            if isinstance(role, str) and isinstance(model, str) and model.strip():
                role_models[role] = model.strip()
    state.role_models = role_models

    provider = config.get("provider")
    if isinstance(provider, str) and provider.strip():
        state.provider = provider.strip()
        state.provider_label = PROVIDER_LABEL_BY_PROVIDER.get(state.provider)
        state.endpoint = resolve_endpoint_by_provider(state.provider)

    if "reviewer" in role_models:
        state.model = role_models["reviewer"]
    elif role_models:
        state.model = next(iter(role_models.values()))

    state.agent_profile = f"Configured ({len(role_models)} roles)" if role_models else "(not set)"
    state.agents_ready = all(bool(role_models.get(role)) for role in REQUIRED_ROLES)


def resolve_endpoint(option: ProviderOption) -> str:
    endpoint = os.environ.get(option.endpoint_env, "").strip() or option.default_endpoint
    return normalize_endpoint(endpoint)


def resolve_endpoint_by_provider(provider: str) -> Optional[str]:
    for option in PROVIDER_OPTIONS:
        if option.provider == provider:
            endpoint = resolve_endpoint(option)
            return endpoint or None
    return None


def fetch_json(url: str, headers: Optional[Dict[str, str]] = None, timeout: float = 3.0) -> Dict[str, Any]:
    req = Request(url=url, headers=headers or {}, method="GET")
    with urlopen(req, timeout=timeout) as response:
        payload = response.read().decode("utf-8")
    parsed = json.loads(payload)
    if not isinstance(parsed, dict):
        raise ValueError("response is not an object")
    return parsed


def fetch_openai_compatible_models(endpoint: str, api_key: Optional[str]) -> List[str]:
    if endpoint.endswith("/models"):
        models_url = endpoint
    elif endpoint.endswith("/v1"):
        models_url = build_url(endpoint, "models")
    else:
        models_url = build_url(endpoint, "v1/models")

    headers = {"Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = fetch_json(models_url, headers=headers)
    data = payload.get("data")
    if not isinstance(data, list):
        return []

    names: List[str] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        model_id = item.get("id")
        if isinstance(model_id, str) and model_id.strip():
            names.append(model_id.strip())
    return sorted(set(names))


def fetch_anthropic_models(endpoint: str, api_key: str) -> List[str]:
    if endpoint.endswith("/v1/models"):
        models_url = endpoint
    else:
        models_url = build_url(endpoint, "v1/models")

    payload = fetch_json(
        models_url,
        headers={
            "Accept": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
    )
    data = payload.get("data")
    if not isinstance(data, list):
        return []

    names: List[str] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        model_id = item.get("id") or item.get("name")
        if isinstance(model_id, str) and model_id.strip():
            names.append(model_id.strip())
    return sorted(set(names))


def fetch_ollama_models(endpoint: str) -> List[str]:
    if endpoint.endswith("/api/tags"):
        tags_url = endpoint
    elif endpoint.endswith("/api"):
        tags_url = build_url(endpoint, "tags")
    else:
        tags_url = build_url(endpoint, "api/tags")

    payload = fetch_json(tags_url)
    models = payload.get("models")
    if not isinstance(models, list):
        return []

    names: List[str] = []
    for item in models:
        if not isinstance(item, dict):
            continue
        name = item.get("name") or item.get("model")
        if isinstance(name, str) and name.strip():
            names.append(name.strip())
    return sorted(set(names))


def fetch_models_for_provider(option: ProviderOption) -> Tuple[List[str], Optional[str], Optional[str]]:
    endpoint = resolve_endpoint(option)
    if not endpoint:
        return [], None, f"{option.endpoint_env} 설정이 필요합니다."

    try:
        if option.model_api == "ollama":
            models = fetch_ollama_models(endpoint)
            if not models:
                return [], endpoint, "Ollama가 실행 중인지 확인"
            return models, endpoint, None

        if option.model_api == "anthropic":
            api_key = os.environ.get(option.auth_env or "", "").strip()
            if not api_key:
                return [], endpoint, f"{option.auth_env} 환경변수가 필요합니다."
            models = fetch_anthropic_models(endpoint, api_key)
            if not models:
                return [], endpoint, "Anthropic 모델 목록을 가져오지 못했습니다."
            return models, endpoint, None

        api_key = os.environ.get(option.auth_env or "", "").strip() if option.auth_env else ""
        if option.provider == "openai" and not api_key:
            return [], endpoint, "OPENAI_API_KEY 환경변수가 필요합니다."

        models = fetch_openai_compatible_models(endpoint, api_key or None)
        if not models:
            if option.provider == "lmstudio":
                return [], endpoint, "LM Studio가 실행 중인지 확인"
            if option.provider == "custom":
                return [], endpoint, "Custom Endpoint에서 모델을 찾지 못했습니다."
            return [], endpoint, "모델 목록을 가져오지 못했습니다."
        return models, endpoint, None
    except (HTTPError, URLError, TimeoutError, OSError, json.JSONDecodeError, UnicodeDecodeError, ValueError):
        if option.provider == "ollama":
            return [], endpoint, "Ollama가 실행 중인지 확인"
        return [], endpoint, "모델 목록 요청에 실패했습니다."


def write_provider_model_to_config(state: TuiState) -> bool:
    if not state.provider or not state.model:
        return False

    config = load_agents_config()
    if not config:
        config = {}

    config["provider"] = state.provider
    models = config.get("models")
    if not isinstance(models, dict):
        models = {}

    target_roles = list(models.keys()) or list(REQUIRED_ROLES) + ["aggregator", "judge"]
    for role in target_roles:
        if not isinstance(role, str) or not role:
            continue
        models[role] = state.model
    config["models"] = models
    return save_agents_config(config)


def validate_agents(state: TuiState) -> Tuple[bool, str]:
    missing_roles = [role for role in REQUIRED_ROLES if not state.role_models.get(role)]
    missing_prompts = [role for role in REQUIRED_ROLES if not (PROMPTS_DIR / f"{role}.md").exists()]

    if not missing_roles and not missing_prompts:
        return True, "agents/config.yml + prompts 검증 완료"

    issues = []
    if missing_roles:
        issues.append(f"missing models: {', '.join(missing_roles)}")
    if missing_prompts:
        issues.append(f"missing prompts: {', '.join(missing_prompts)}")
    return False, "; ".join(issues)


def run_ui() -> str:
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        return ""

    state = TuiState()
    sync_state_from_config(state)

    input_area = TextArea(
        multiline=False,
        completer=slash_completer,
        complete_while_typing=True,
        prompt="> ",
    )

    def set_status(text: str, level: str = "info") -> None:
        state.status_msg = text
        state.status_level = level

    def clamp_selected_index() -> None:
        if not state.picker_items:
            state.selected_index = 0
            return
        state.selected_index = min(state.selected_index, len(state.picker_items) - 1)

    def refresh_picker_items() -> List[str]:
        query = input_area.text.strip()
        state.picker_items = rank_options(state.picker_source_items, query)
        clamp_selected_index()
        return state.picker_items

    def open_picker(mode: str, title: str, items: List[str], initial_query: str = "", status: str = "") -> None:
        state.mode = mode
        state.selected_index = 0
        state.picker_title = title
        state.picker_source_items = list(items)
        input_area.text = initial_query
        input_area.buffer.cursor_position = len(initial_query)
        refresh_picker_items()
        if status:
            set_status(status, "info")

    def close_picker(cancelled: bool = False) -> None:
        state.mode = MODE_NORMAL
        state.selected_index = 0
        state.picker_items = []
        state.picker_source_items = []
        state.picker_title = "Picker"
        input_area.text = ""
        if cancelled:
            set_status("Selection cancelled.", "warn")

    def get_left_dashboard_fragments() -> List[Tuple[str, str]]:
        provider_display = display_or_not_set(state.provider_label or state.provider)
        model_display = display_or_not_set(state.model)
        endpoint_display = display_or_not_set(state.endpoint)
        agents_display = display_or_not_set(state.agent_profile)

        provider_class = "class:value.ok" if state.provider else "class:value.missing"
        model_class = "class:value.ok" if state.model else "class:value.missing"
        endpoint_class = "class:value.ok" if state.endpoint else "class:value.missing"
        agents_class = "class:value.ok" if state.agents_ready else "class:value.missing"

        return [
            ("class:title", " Bro Where Test?\n"),
            ("class:label", " Provider: "),
            (provider_class, f"{provider_display}\n"),
            ("class:label", " Model   : "),
            (model_class, f"{model_display}\n"),
            ("class:label", " Endpoint: "),
            (endpoint_class, f"{endpoint_display}\n"),
            ("class:label", " Agents  : "),
            (agents_class, f"{agents_display}\n"),
            ("class:muted", f" {Path.cwd()}\n"),
            ("class:status.warn", f" Warning: {state.status_msg}\n") if state.status_msg else ("", ""),
        ]

    def get_right_dashboard_fragments() -> List[Tuple[str, str]]:
        mode_display = state.mode.replace("_", " ").title()
        ready_class = "class:value.ok" if state.agents_ready else "class:value.missing"
        fragments: List[Tuple[str, str]] = [
            ("class:section", " Runtime\n"),
            ("class:label", " Mode   : "),
            ("class:value.accent", f"{mode_display}\n"),
            ("class:label", " Ready  : "),
            (ready_class, f"{'yes' if state.agents_ready else 'no'}\n"),
            ("", "\n"),
            ("class:section", " Team Roles\n"),
        ]

        if state.role_models:
            for role, model in sorted(state.role_models.items()):
                fragments.extend(
                    [
                        ("class:label", f" {role}: "),
                        ("class:option", f"{model}\n"),
                    ]
                )
        else:
            fragments.append(("class:muted", " (no configured role models)\n"))

        if state.status_msg:
            fragments.append(("class:status.warn", f" Warning: {state.status_msg}\n"))
        return fragments

    top_dashboard = Frame(
        VSplit(
            [
                Window(
                    FormattedTextControl(get_left_dashboard_fragments),
                    width=58,
                    dont_extend_height=True,
                ),
                Window(width=1, char="│", style="class:divider"),
                Window(
                    FormattedTextControl(get_right_dashboard_fragments),
                    dont_extend_height=True,
                ),
            ]
        ),
        title="",
    )

    input_frame = Frame(input_area, title="")
    input_box = HSplit([input_frame], height=3)

    def get_commands_fragments() -> List[Tuple[str, str]]:
        fragments: List[Tuple[str, str]] = [("class:section", " Commands\n")]
        for command, description in BASE_COMMAND_HINTS:
            fragments.extend(
                [
                    ("class:cmd", command),
                    ("class:muted", f"  {description}\n"),
                ]
            )

        if state.status_msg:
            fragments.extend(
                [
                    ("class:status.warn", "\n Warning: "),
                    ("class:status.warn", f"{state.status_msg}\n"),
                ]
            )
        return fragments

    bottom_commands = Window(FormattedTextControl(get_commands_fragments), height=8)

    def get_picker_fragments() -> List[Tuple[str, str]]:
        options = refresh_picker_items()
        query = input_area.text.strip()
        fragments: List[Tuple[str, str]] = [
            ("class:section", f" {state.picker_title}\n"),
            ("class:muted", " Search: "),
            ("class:value.accent", f"{query or '(type to filter)'}\n\n"),
        ]

        if not options:
            fragments.append(("class:status.error", " No matching results.\n"))
            return fragments

        for index, option in enumerate(options):
            if index == state.selected_index:
                fragments.append(("class:selected", f" > {option}\n"))
            else:
                fragments.append(("class:option", f"   {option}\n"))
        return fragments

    picker_overlay = ConditionalContainer(
        content=Frame(
            Window(
                FormattedTextControl(get_picker_fragments),
                height=10,
                dont_extend_height=True,
            ),
            title="Picker",
        ),
        filter=Condition(lambda: state.mode in PICKER_MODES),
    )

    root = HSplit(
        [
            top_dashboard,
            Window(height=1, char="-", style="class:divider"),
            input_box,
            Window(height=1, char="-", style="class:divider"),
            bottom_commands,
            picker_overlay,
        ]
    )

    kb = KeyBindings()

    @kb.add("up")
    def _(event) -> None:
        if state.mode not in PICKER_MODES:
            return
        options = refresh_picker_items()
        if not options:
            return
        state.selected_index = max(0, state.selected_index - 1)
        event.app.invalidate()

    @kb.add("down")
    def _(event) -> None:
        if state.mode not in PICKER_MODES:
            return
        options = refresh_picker_items()
        if not options:
            return
        state.selected_index = min(len(options) - 1, state.selected_index + 1)
        event.app.invalidate()

    def handle_agent_action(action: str) -> None:
        if action == AGENT_ACTION_SYNC:
            sync_state_from_config(state)
            set_status("agents/config.yml 동기화 완료", "success")
            return

        if action == AGENT_ACTION_SAVE:
            if state.provider is None or state.model is None:
                set_status("먼저 /api로 provider/model 설정하세요", "error")
                return
            if write_provider_model_to_config(state):
                sync_state_from_config(state)
                set_status("provider/model을 agents/config.yml에 저장했습니다.", "success")
            else:
                if yaml is None:
                    set_status("저장을 위해 pyyaml 설치가 필요합니다.", "error")
                else:
                    set_status("agents/config.yml 저장에 실패했습니다.", "error")
            return

        ok, message = validate_agents(state)
        state.agents_ready = ok
        set_status(message, "success" if ok else "warn")

    def handle_picker_selection() -> Tuple[bool, str]:
        options = refresh_picker_items()
        if not options:
            set_status("No matching results.", "error")
            return False, ""

        selected = options[state.selected_index]

        if state.mode == MODE_PICK_PROVIDER:
            option = PROVIDER_BY_LABEL.get(selected)
            if option is None:
                set_status("지원하지 않는 provider 항목입니다.", "error")
                return False, ""
            models, endpoint, error = fetch_models_for_provider(option)
            if error:
                state.provider = option.provider
                state.provider_label = option.label
                state.endpoint = endpoint
                set_status(error, "error")
                return False, ""

            state.provider = option.provider
            state.provider_label = option.label
            state.endpoint = endpoint
            open_picker(
                MODE_PICK_MODEL,
                "Select Model",
                models,
                initial_query="",
                status="모델을 선택하세요.",
            )
            return False, ""

        if state.mode == MODE_PICK_MODEL:
            state.model = selected
            if state.provider is None:
                state.provider = infer_provider_from_model(state.model)
                state.provider_label = PROVIDER_LABEL_BY_PROVIDER.get(state.provider)

            saved = write_provider_model_to_config(state)
            sync_state_from_config(state)
            close_picker(cancelled=False)
            if saved:
                set_status(f"Provider/Model saved: {state.provider}/{state.model}", "success")
            else:
                if yaml is None:
                    set_status(
                        f"Provider/Model selected: {state.provider}/{state.model} (pyyaml 설치 시 config 저장)",
                        "warn",
                    )
                else:
                    set_status(f"Provider/Model selected: {state.provider}/{state.model}", "warn")
            return False, ""

        if state.mode == MODE_PICK_AGENT:
            close_picker(cancelled=False)
            handle_agent_action(selected)
            return False, ""

        return False, ""

    def handle_command(text: str) -> Tuple[bool, str]:
        if text == "/api" or text.startswith("/api "):
            query = text[4:].strip()
            open_picker(
                MODE_PICK_PROVIDER,
                "Select Provider",
                [option.label for option in PROVIDER_OPTIONS],
                initial_query=query,
                status="provider를 선택하세요.",
            )
            return False, ""

        if text == "/agents" or text.startswith("/agents "):
            query = text[7:].strip()
            open_picker(
                MODE_PICK_AGENT,
                "Agent Actions",
                AGENT_ACTIONS,
                initial_query=query,
                status="원하는 agent 작업을 선택하세요.",
            )
            return False, ""

        if text in {"/help", "/?"}:
            set_status("도움말: /api, /agents, /clear, /help, /quit", "info")
            return False, ""

        if text == "/clear":
            set_status("Input cleared.", "success")
            return False, ""

        if text in {"/quit", "/exit"}:
            return True, ""

        set_status(f"Unknown command: {text}", "warn")
        return False, ""

    def handle_chat(text: str) -> Tuple[bool, str]:
        if state.provider is None or state.model is None:
            set_status("먼저 /api로 provider/model 설정하세요", "error")
            return False, ""

        if not state.agents_ready:
            set_status("/agents로 config 동기화 또는 검증을 먼저 진행하세요", "warn")
            return False, ""

        return True, text

    @kb.add("enter")
    def _(event) -> None:
        text = input_area.text.strip()

        if state.mode in PICKER_MODES:
            should_exit, result = handle_picker_selection()
        elif text.startswith("/"):
            should_exit, result = handle_command(text)
        else:
            should_exit, result = handle_chat(text)

        input_area.text = ""
        event.app.invalidate()

        if should_exit:
            event.app.exit(result=result)

    @kb.add("escape")
    def _(event) -> None:
        if state.mode in PICKER_MODES:
            close_picker(cancelled=True)
            event.app.invalidate()

    style = Style.from_dict(
        {
            "title": "bold #7dd3fc",
            "section": "bold #86efac",
            "label": "#93c5fd",
            "muted": "#94a3b8",
            "cmd": "bold #67e8f9",
            "option": "#e2e8f0",
            "selected": "reverse",
            "value.ok": "#86efac",
            "value.missing": "#fca5a5",
            "value.accent": "#fdba74",
            "status.info": "#93c5fd",
            "status.success": "#86efac",
            "status.warn": "#fcd34d",
            "status.error": "#fca5a5",
            "divider": "fg:#334155",
            "frame.border": "fg:#334155",
            "frame.label": "bold #7dd3fc",
        }
    )

    pt_app = Application(
        layout=Layout(root),
        key_bindings=kb,
        style=style,
        full_screen=True,
        color_depth=ColorDepth.TRUE_COLOR,
    )

    try:
        return pt_app.run()
    except Exception as exc:
        if NoConsoleScreenBufferError is not None and isinstance(exc, NoConsoleScreenBufferError):
            return ""
        raise


def launch_ui() -> None:
    text = run_ui()
    if text:
        typer.echo(f"YOU TYPED: {text}")


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is None:
        launch_ui()


@app.command()
def run() -> None:
    launch_ui()
