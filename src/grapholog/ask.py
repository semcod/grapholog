"""Bounded PL/EN interface for inert extraction-plan previews and read-only ticket status."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shlex
import sqlite3
import subprocess
import unicodedata

from .planfile_bridge import read_json, status
from .render import safe
from .service import query

_OPERATIONS = {
    "plan": (
        ("pokaż plan ekstrakcji", "podgląd planu ekstrakcji", "zaplanuj ekstrakcję"),
        ("show extraction plan", "preview extraction plan", "plan extraction"),
        [
            {"name": "db", "flag": "--db", "type": "string", "required": False},
            {"name": "config", "flag": "--config", "type": "string", "required": False},
        ],
    ),
    "status": (
        ("pokaż status ticketów", "pokaż status zadań", "status ticketów"),
        ("show ticket status", "show tickets status", "ticket status"),
        [
            {"name": "state", "flag": "--state", "type": "string", "required": False},
        ],
    ),
}
_FORBIDDEN_PROMPT_CHARS = ';&|$`<>\\"'


def _fold(text: str) -> str:
    """Fold Polish and Latin text consistently with ApiFit phrase matching."""
    plain = unicodedata.normalize("NFD", text.casefold().replace("ł", "l"))
    return "".join(ch for ch in plain if not unicodedata.combining(ch))


def _argv(action: str) -> list[str]:
    return ["grapholog", "tickets", action]


def registry() -> dict:
    """Publish the bounded read-only CLI registry used by native and ApiFit matchers."""
    endpoints = []
    for action, (pl, en, context_specs) in _OPERATIONS.items():
        base = _argv(action)
        endpoints.append({
            "id": f"grapholog.tickets.{action}",
            "service": "grapholog",
            "title": f"tickets {action}",
            "protocol": "cli",
            "readOnly": True,
            "effects": ["read"],
            "requiresConfirmation": False,
            "parameters": [],
            "cli": {"binary": "grapholog", "commandTemplate": " ".join(base)},
            "nlIntents": [
                {"lang": "pl", "phrases": list(pl)},
                {"lang": "en", "phrases": list(en)},
            ],
            "x-apifit-context": [dict(spec) for spec in context_specs],
        })
    return {
        "schema": "wellmanifest.api-registry/v1",
        "version": "1.0.0",
        "services": [{"id": "grapholog", "name": "Grapholog", "protocol": "cli"}],
        "endpoints": endpoints,
    }


def _validate_path_arg(name: str, value: str | Path) -> str:
    """Validate one typed file path parameter without allowing flags or shell syntax."""
    text = str(value) if isinstance(value, Path) else value
    if (not isinstance(text, str) or not text or len(text) > 256 or not text.isprintable()
            or text.startswith(("-", "@")) or any(ch in text for ch in _FORBIDDEN_PROMPT_CHARS)):
        raise ValueError(f"invalid {name} path parameter")
    return text


def _native(prompt: str) -> tuple[str, list[str]]:
    """Match one complete PL/EN utterance to an allowed read-only tickets command."""
    if (not isinstance(prompt, str) or not 0 < len(prompt) <= 512 or not prompt.isprintable()
            or any(ch in prompt for ch in _FORBIDDEN_PROMPT_CHARS)):
        raise ValueError("expected one bounded natural-language command")
    words = prompt.strip().removesuffix("?").strip().split()
    if words and _fold(words[0]) in ("prosze", "please"):
        words = words[1:]
    if not words:
        raise ValueError("unknown Grapholog intent")
    phrase = _fold(" ".join(words))
    for action, (pl, en, _) in _OPERATIONS.items():
        for alias in (*pl, *en):
            if phrase == _fold(alias):
                return action, _argv(action)
    raise ValueError("unknown Grapholog intent")


def _apifit():
    try:
        from apifit.ask import ask
    except ModuleNotFoundError as exc:
        if exc.name not in ("apifit", "apifit.ask"):
            raise
        return None, None
    try:
        from apifit.context import ask_context
    except ModuleNotFoundError as exc:
        if exc.name != "apifit.context":
            raise
        ask_context = None
    return ask, ask_context


def preview(prompt: str, *, db: str | Path | None = None, config: str | Path | None = None,
            state: str | Path | None = None) -> dict:
    """Return an inert argv preview for one bounded PL/EN Grapholog request."""
    action, base = _native(prompt)
    if action == "plan":
        if state is not None:
            raise ValueError("--state is only valid for ticket status")
        if (db is None) != (config is None):
            raise ValueError("plan requires both --db and --config when bound")
        if db is not None and config is not None:
            context = {"db": _validate_path_arg("db", db), "config": _validate_path_arg("config", config)}
            argv = [*base, "--db", context["db"], "--config", context["config"]]
        else:
            context = {}
            argv = list(base)
    else:
        if db is not None or config is not None:
            raise ValueError("--db and --config are only valid for extraction plan")
        if state is not None:
            context = {"state": _validate_path_arg("state", state)}
            argv = [*base, "--state", context["state"]]
        else:
            context = {}
            argv = list(base)

    ask, ask_context = _apifit()
    source = "native"
    if ask is not None:
        reg = registry()
        result = ask_context(prompt, reg, context) if ask_context is not None else ask(prompt, reg)
        expected = argv if ask_context is not None else base
        if (not isinstance(result, dict) or result.get("schema") != "apifit/ask/v1"
                or result.get("executed") is not False
                or result.get("operation") != f"grapholog.tickets.{action}"
                or result.get("argv") != expected):
            raise ValueError("conflicting ApiFit command")
        source = "apifit-context" if ask_context is not None else "apifit"

    return {
        "schema": "grapholog.ask/v1",
        "source": source,
        "operation": f"grapholog.tickets.{action}",
        "argv": argv,
        "shell": shlex.join(argv),
        "executed": False,
    }


def _existing_file(name: str, value: str | Path) -> Path:
    text = _validate_path_arg(name, value)
    path = Path(text)
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{name} must be an existing regular file")
    parent = path.parent.absolute()
    if parent.resolve() != parent:
        raise ValueError(f"{name} path traverses a symlink")
    return path


def execute(prompt: str, *, db: str | Path | None = None, config: str | Path | None = None,
            state: str | Path | None = None) -> dict:
    """Execute one explicitly requested read-only extraction plan or ticket status query."""
    planned = preview(prompt, db=db, config=config, state=state)
    operation = planned["operation"]
    if operation == "grapholog.tickets.plan":
        if db is None or config is None:
            raise ValueError("--db and --config are required to run extraction plan")
        db_path = _existing_file("db", db)
        config_path = _existing_file("config", config)
        return query(db_path, "extraction_plan", config=read_json(config_path))["data"]
    if state is None:
        raise ValueError("--state is required to run ticket status")
    state_path = _existing_file("state", state)
    # Natural-language status reads stay strictly non-mutating.
    return status(state_path, reconcile=False)


def main(argv=None) -> int:
    cli = argparse.ArgumentParser(prog="grapholog", description=__doc__)
    sub = cli.add_subparsers(dest="command", required=True)
    ask_parser = sub.add_parser("ask", help="preview an inert PL/EN tickets command, or run read-only with --run")
    ask_parser.add_argument("prompt")
    ask_parser.add_argument("--db")
    ask_parser.add_argument("--config")
    ask_parser.add_argument("--state")
    ask_parser.add_argument("--run", action="store_true", help="execute the matched read-only plan or status query")
    sub.add_parser("api-registry", help="emit the read-only ApiFit registry JSON")
    args = cli.parse_args(argv)
    try:
        if args.command == "api-registry":
            result = registry()
        elif args.run:
            result = execute(args.prompt, db=args.db, config=args.config, state=args.state)
        else:
            result = preview(args.prompt, db=args.db, config=args.config, state=args.state)
    except (ValueError, KeyError, OSError, sqlite3.Error, subprocess.SubprocessError) as exc:
        print(json.dumps({"status": "blocked", "error": safe(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
