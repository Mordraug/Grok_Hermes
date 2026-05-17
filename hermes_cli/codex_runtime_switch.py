"""Shared logic for the /codex-runtime slash-command.

Authoritative runtime state lives under `codex_runtime.*`.
`model.openai_runtime` is legacy compatibility only and is neutralized by
rollback so old values do not continue to enable Codex app-server.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)

VALID_RUNTIMES = ("auto", "codex_app_server")
DEFAULT_RUNTIME_TOOLS = []
DEFAULT_CODEX_RUNTIME = {"enabled": False, "mode": "responses_only", "allow_runtime_tools": []}


@dataclass
class CodexRuntimeStatus:
    success: bool
    new_value: Optional[str] = None
    old_value: Optional[str] = None
    message: str = ""
    requires_new_session: bool = False
    codex_binary_ok: bool = True
    codex_version: Optional[str] = None


def parse_args(arg_string: str) -> tuple[Optional[str], list[str]]:
    raw = (arg_string or "").strip().lower()
    if not raw:
        return None, []
    if raw in ("on", "codex", "enable"):
        return "codex_app_server", []
    if raw in ("off", "default", "disable", "hermes", "rollback"):
        return "auto", []
    if raw == "status":
        return None, []
    if raw in VALID_RUNTIMES:
        return raw, []
    return None, [f"Unknown runtime {raw!r}. Use one of: auto, codex_app_server, on, off"]


def _get_codex_runtime(config: dict) -> dict:
    runtime = config.get("codex_runtime") if isinstance(config, dict) else None
    return runtime if isinstance(runtime, dict) else {}


def get_current_runtime(config: dict) -> str:
    if not isinstance(config, dict):
        return "auto"
    runtime = _get_codex_runtime(config)
    if runtime.get("enabled") is True and str(runtime.get("mode") or "").strip().lower() == "app_server":
        return "codex_app_server"
    return "auto"


def get_legacy_runtime(config: dict) -> str:
    """Read legacy model.openai_runtime for compatibility visibility only."""
    if not isinstance(config, dict):
        return "auto"
    model_cfg = config.get("model") or {}
    if not isinstance(model_cfg, dict):
        return "auto"
    value = str(model_cfg.get("openai_runtime") or "").strip().lower()
    return value if value in VALID_RUNTIMES else "auto"


def _disable_codex_runtime(config: dict) -> None:
    config["codex_runtime"] = dict(DEFAULT_CODEX_RUNTIME)
    model_cfg = config.get("model")
    if isinstance(model_cfg, dict):
        model_cfg.pop("openai_runtime", None)


def _enable_codex_runtime(config: dict) -> None:
    config["codex_runtime"] = {"enabled": True, "mode": "app_server", "allow_runtime_tools": list(DEFAULT_RUNTIME_TOOLS)}
    if not isinstance(config.get("model"), dict):
        config["model"] = {}
    # Compatibility marker only. Runtime routing ignores this unless the
    # authoritative codex_runtime gate is also open.
    config["model"]["openai_runtime"] = "codex_app_server"


def set_runtime(config: dict, new_value: str) -> str:
    if new_value not in VALID_RUNTIMES:
        raise ValueError(f"invalid runtime {new_value!r}; must be one of {VALID_RUNTIMES}")
    old = get_current_runtime(config)
    if new_value == "codex_app_server":
        _enable_codex_runtime(config)
    else:
        _disable_codex_runtime(config)
    return old


def check_codex_binary_ok() -> tuple[bool, Optional[str]]:
    try:
        from agent.transports.codex_app_server import check_codex_binary
        return check_codex_binary()
    except Exception as exc:  # pragma: no cover
        return False, f"codex check failed: {exc}"


def _runtime_status_lines(config: dict) -> list[str]:
    runtime = _get_codex_runtime(config)
    model_cfg = config.get("model") if isinstance(config.get("model"), dict) else {}
    provider = str(model_cfg.get("provider") or "unknown").strip() or "unknown"
    model = str(model_cfg.get("default") or model_cfg.get("model") or "unknown").strip() or "unknown"
    raw_allowed = runtime.get("allow_runtime_tools") if isinstance(runtime.get("allow_runtime_tools"), list) else []
    if not isinstance(raw_allowed, list):
        raw_allowed = []
    blocked_tools = {"memory", "session_search", "send_message", "cronjob", "clarify", "todo", "delegate_task"}
    allowed = [
        str(name).strip()
        for name in raw_allowed
        if isinstance(name, str) and str(name).strip() and str(name).strip() not in blocked_tools
    ]
    gate_open = runtime.get("enabled") is True and str(runtime.get("mode") or "").strip().lower() == "app_server"
    active_mode = "codex_app_server" if gate_open else "normal_tool_loop"
    legacy = model_cfg.get("openai_runtime") if isinstance(model_cfg, dict) else None
    return [
        f"provider/model: {provider} / {model}",
        f"active execution mode: {active_mode}",
        f"gate state: codex_runtime.enabled={runtime.get('enabled') is True} mode={str(runtime.get('mode') or 'responses_only')}",
        f"codex_runtime.enabled: {runtime.get('enabled') is True}",
        f"allowed runtime tools: {', '.join(allowed) if allowed else '(none)'}",
        f"legacy openai_runtime: {legacy!r}",
    ]


def apply(config: dict, new_value: Optional[str], *, persist_callback=None) -> CodexRuntimeStatus:
    current = get_current_runtime(config)
    _binary_check: Optional[tuple[bool, Optional[str]]] = None

    def _check_binary_cached() -> tuple[bool, Optional[str]]:
        nonlocal _binary_check
        if _binary_check is None:
            _binary_check = check_codex_binary_ok()
        return _binary_check

    if new_value is None:
        ok, ver = _check_binary_cached()
        msg = "\n".join([*_runtime_status_lines(config), f"codex CLI: {'OK ' + str(ver) if ok else 'not available — ' + (ver or 'install with `npm i -g @openai/codex`')}"])
        return CodexRuntimeStatus(True, current, current, msg, False, ok, ver if ok else None)

    if new_value == current:
        return CodexRuntimeStatus(True, current, current, f"codex_runtime already set to {current}")

    if new_value == "codex_app_server":
        ok, ver_or_msg = _check_binary_cached()
        if not ok:
            return CodexRuntimeStatus(False, None, current, "\n".join(["Cannot enable codex_app_server runtime:", f"{ver_or_msg or 'codex CLI not available'}", "Install with: npm i -g @openai/codex"]), False, False, None)

    set_runtime(config, new_value)
    if persist_callback is not None:
        try:
            persist_callback(config)
        except Exception as exc:
            logger.exception("failed to persist openai_runtime change")
            return CodexRuntimeStatus(False, new_value, current, f"updated config in memory but persist failed: {exc}")

    msg_lines = [f"openai_runtime: {current} → {new_value}", *_runtime_status_lines(config)]
    if new_value == "codex_app_server":
        ok, ver = _check_binary_cached()
        if ok:
            msg_lines.append(f"codex CLI: {ver}")
        try:
            from hermes_cli.codex_runtime_plugin_migration import migrate
            runtime_cfg = _get_codex_runtime(config)
            allowed_tools = runtime_cfg.get("allow_runtime_tools") if isinstance(runtime_cfg.get("allow_runtime_tools"), list) else []
            mig_report = migrate(
                config,
                expose_hermes_tools=bool(allowed_tools),
            )
            user_servers = [s for s in mig_report.migrated if s != "hermes-tools"]
            if user_servers:
                msg_lines.append(f"Migrated {len(user_servers)} MCP server(s): {', '.join(user_servers)}")
            if getattr(mig_report, "wrote_permissions_default", None):
                msg_lines.append(f"Default sandbox: {mig_report.wrote_permissions_default}")
            if "hermes-tools" in mig_report.migrated:
                msg_lines.append("Hermes tool callback registered: codex can now use web_search, web_extract, browser_*, vision_analyze, image_generate, skill_view, skills_list, text_to_speech, kanban_* via MCP.")
                msg_lines.append("(delegate_task, memory, session_search, todo run only on the default Hermes runtime.)")
                msg_lines.append("via MCP")
        except Exception as exc:
            msg_lines.append(f"⚠ MCP migration skipped: {exc}")
        msg_lines.append("Codex app-server is enabled only for codex_runtime.enabled=True and codex_runtime.mode=app_server.")
        msg_lines.append("Hermes callback tools are exposed only when codex_runtime.allow_runtime_tools is non-empty.")
        msg_lines.append("Effective on next session — current cached agent keeps the prior runtime to preserve prompt cache.")
    else:
        msg_lines.append("Codex app-server disabled; Hermes normal tool loop is restored.")
        msg_lines.append("Restart/session may be needed for already-cached agents.")
    return CodexRuntimeStatus(True, new_value, current, "\n".join(msg_lines), True)
