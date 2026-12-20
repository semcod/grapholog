import importlib.util
import json
import shlex
from pathlib import Path

import pytest

from grapholog import ask, cli, tickets_cli
from grapholog.workspace import index_workspace

PLAN_PROMPTS = [
    "pokaż plan ekstrakcji",
    "pokaz plan ekstrakcji?",
    "proszę podgląd planu ekstrakcji",
    "zaplanuj ekstrakcję",
    "show extraction plan",
    "Please preview extraction plan?",
    "plan extraction",
]

STATUS_PROMPTS = [
    "pokaż status ticketów",
    "pokaz status zadan?",
    "proszę status ticketów",
    "show ticket status",
    "Please show tickets status?",
    "ticket status",
]


@pytest.mark.parametrize("prompt", PLAN_PROMPTS)
def test_native_plan_preview(monkeypatch, prompt):
    monkeypatch.setattr(ask, "_apifit", lambda: (None, None))
    bare = ask.preview(prompt)
    assert bare["source"] == "native" and bare["executed"] is False
    assert bare["operation"] == "grapholog.tickets.plan"
    assert bare["argv"] == ["grapholog", "tickets", "plan"]
    assert shlex.split(bare["shell"]) == bare["argv"]

    bound = ask.preview(prompt, db="index.sqlite", config="cfg.json")
    assert bound["argv"] == ["grapholog", "tickets", "plan", "--db", "index.sqlite", "--config", "cfg.json"]
    assert shlex.split(bound["shell"]) == bound["argv"] and bound["executed"] is False


@pytest.mark.parametrize("prompt", STATUS_PROMPTS)
def test_native_status_preview(monkeypatch, prompt):
    monkeypatch.setattr(ask, "_apifit", lambda: (None, None))
    bare = ask.preview(prompt)
    assert bare["source"] == "native" and bare["executed"] is False
    assert bare["operation"] == "grapholog.tickets.status"
    assert bare["argv"] == ["grapholog", "tickets", "status"]

    bound = ask.preview(prompt, state="bindings.json")
    assert bound["argv"] == ["grapholog", "tickets", "status", "--state", "bindings.json"]
    assert shlex.split(bound["shell"]) == bound["argv"] and bound["executed"] is False


@pytest.mark.parametrize(
    "prompt, kwargs",
    [
        *[(p, {}) for p in PLAN_PROMPTS],
        *[(p, {}) for p in STATUS_PROMPTS],
    ],
)
def test_apifit_ask_parity(monkeypatch, prompt, kwargs):
    api = pytest.importorskip("apifit.ask")
    monkeypatch.setattr(ask, "_apifit", lambda: (None, None))
    expected = ask.preview(prompt, **kwargs)
    monkeypatch.setattr(ask, "_apifit", lambda: (api.ask, None))
    actual = ask.preview(prompt, **kwargs)
    assert actual == {**expected, "source": "apifit"}


def test_apifit_context_parity(monkeypatch):
    api = pytest.importorskip("apifit.ask")
    ctx = pytest.importorskip("apifit.context")
    monkeypatch.setattr(ask, "_apifit", lambda: (api.ask, ctx.ask_context))

    plan_res = ask.preview("pokaż plan ekstrakcji", db="index.sqlite", config="cfg.json")
    assert plan_res["source"] == "apifit-context"
    assert plan_res["argv"] == ["grapholog", "tickets", "plan", "--db", "index.sqlite", "--config", "cfg.json"]
    assert plan_res["executed"] is False

    status_res = ask.preview("show ticket status", state="bindings.json")
    assert status_res["source"] == "apifit-context"
    assert status_res["argv"] == ["grapholog", "tickets", "status", "--state", "bindings.json"]
    assert status_res["executed"] is False


def test_missing_apifit_falls_back_native(monkeypatch):
    monkeypatch.setattr(ask, "_apifit", lambda: (None, None))
    res = ask.preview("show ticket status", state="bindings.json")
    assert res["source"] == "native" and res["executed"] is False


@pytest.mark.parametrize(
    "prompt",
    [
        "",
        "plan",
        "status",
        "materialize plan",
        "dispatch tickets",
        "run tickets",
        "sync github",
        "zmaterializuj plan",
        "reconcile ticket status",
        "pokaż plan ekstrakcji i status ticketów",
        "show extraction plan --output out.json",
        "show ticket status --reconcile",
        "show extraction plan; rm -rf /",
        "show ticket status\nshow extraction plan",
    ],
)
def test_invalid_prompt_rejected_before_apifit(monkeypatch, prompt):
    monkeypatch.setattr(ask, "_apifit", lambda: pytest.fail("invalid prompt reached ApiFit"))
    with pytest.raises(ValueError):
        ask.preview(prompt)


def test_invalid_context_and_conflicting_apifit(monkeypatch, tmp_path):
    with pytest.raises(ValueError):
        ask.preview("show extraction plan", state="bindings.json")
    with pytest.raises(ValueError):
        ask.preview("show extraction plan", db="index.sqlite")
    with pytest.raises(ValueError):
        ask.preview("show ticket status", db="index.sqlite")
    with pytest.raises(ValueError):
        ask.preview("show ticket status", state="--reconcile")
    with pytest.raises(ValueError):
        ask.preview("show ticket status", state="@evil")

    link = tmp_path / "link.json"
    target = tmp_path / "real.json"
    target.write_text("{}", encoding="utf-8")
    link.symlink_to(target)
    with pytest.raises(ValueError, match="regular file"):
        ask.execute("show ticket status", state=link)

    for bad_reply in (
        {"schema": "apifit/ask/v1", "operation": "grapholog.tickets.status", "executed": True, "argv": ["grapholog", "tickets", "status"]},
        {"schema": "apifit/ask/v1", "operation": "grapholog.tickets.status", "executed": False, "argv": ["grapholog", "tickets", "status", "--reconcile"]},
        {"schema": "apifit/ask/v1", "operation": "grapholog.tickets.materialize", "executed": False, "argv": ["grapholog", "tickets", "materialize"]},
    ):
        monkeypatch.setattr(ask, "_apifit", lambda reply=bad_reply: (lambda *_: reply, None))
        with pytest.raises(ValueError, match="conflicting ApiFit"):
            ask.preview("show ticket status")


def test_cli_rejects_write_flags_and_serves_registry(capsys):
    with pytest.raises(SystemExit) as exc:
        cli.main(["ask", "show ticket status", "--reconcile"])
    assert exc.value.code == 2

    with pytest.raises(SystemExit) as exc:
        cli.main(["ask", "show extraction plan", "-o", "out.json"])
    assert exc.value.code == 2

    assert cli.main(["api-registry"]) == 0
    reg = json.loads(capsys.readouterr().out)
    assert reg["schema"] == "wellmanifest.api-registry/v1"
    assert [ep["id"] for ep in reg["endpoints"]] == ["grapholog.tickets.plan", "grapholog.tickets.status"]
    assert all(ep["readOnly"] and ep["effects"] == ["read"] for ep in reg["endpoints"])


@pytest.mark.skipif(not importlib.util.find_spec("planfile"), reason="install grapholog[tickets]")
def test_e2e_direct_cli_parity_and_no_writes(tmp_path, capsys, monkeypatch):
    for name in ("alpha", "beta"):
        proj = tmp_path / name
        (proj / "src").mkdir(parents=True)
        (proj / "src/util.py").write_text(
            "def norm(x):\n    if x is None:\n        return ''\n    return str(x).strip().lower()\n",
            encoding="utf-8",
        )
        (proj / "pyproject.toml").write_text(f'[project]\nname="{name}"\nversion="0.1.0"\n', encoding="utf-8")

    db = tmp_path / "idx.sqlite"
    cfg = tmp_path / "cfg.json"
    state = tmp_path / "bindings.json"
    plan_file = tmp_path / "plan.json"
    index_workspace(db, [{"id": "alpha", "path": str(tmp_path / "alpha")}, {"id": "beta", "path": str(tmp_path / "beta")}])
    cfg.write_text(json.dumps({"schema": "grapholog.extraction-config.v1", "coordinator": "alpha"}), encoding="utf-8")

    # Preview must be inert and call neither query nor status nor write paths.
    monkeypatch.setattr(ask, "query", lambda *_a, **_kw: pytest.fail("preview ran query"))
    monkeypatch.setattr(ask, "status", lambda *_a, **_kw: pytest.fail("preview ran status"))
    assert cli.main(["ask", "pokaż plan ekstrakcji", "--db", str(db), "--config", str(cfg)]) == 0
    assert json.loads(capsys.readouterr().out)["executed"] is False
    assert cli.main(["ask", "pokaż status ticketów", "--state", str(state)]) == 0
    assert json.loads(capsys.readouterr().out)["executed"] is False

    # Restore real handlers and compare --run output against direct `grapholog tickets`.
    monkeypatch.undo()
    assert cli.main(["tickets", "plan", "--db", str(db), "--config", str(cfg), "-o", str(plan_file)]) == 0
    direct_plan = json.loads(plan_file.read_text(encoding="utf-8"))
    assert cli.main(["ask", "show extraction plan", "--db", str(db), "--config", str(cfg), "--run"]) == 0
    ask_plan = json.loads(capsys.readouterr().out)
    assert ask_plan == direct_plan
    assert not (tmp_path / "alpha/.planfile").exists()

    # Materialize via tickets_cli, then verify ask status matches direct status and never reconciles.
    assert tickets_cli.main(["materialize", str(plan_file), "--db", str(db), "--state", str(state)]) == 0
    capsys.readouterr()

    snap_before = {
        p.relative_to(tmp_path): p.read_bytes()
        for p in sorted(tmp_path.rglob("*"))
        if p.is_file() and (".planfile" in p.parts or p == state)
    }
    assert cli.main(["tickets", "status", "--state", str(state)]) == 0
    direct_status = json.loads(capsys.readouterr().out)
    assert cli.main(["ask", "pokaż status ticketów", "--state", str(state), "--run"]) == 0
    ask_status = json.loads(capsys.readouterr().out)
    assert ask_status == direct_status

    snap_after = {
        p.relative_to(tmp_path): p.read_bytes()
        for p in sorted(tmp_path.rglob("*"))
        if p.is_file() and (".planfile" in p.parts or p == state)
    }
    assert snap_before == snap_after
    assert cli.main(["ask", "show extraction plan", "--run"]) == 2
    assert json.loads(capsys.readouterr().out)["status"] == "blocked"
