from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "examples/extraction/catalog.registry.policy"
CATALOG = ROOT / "examples/extraction/catalog.json"
PROJECTION = ROOT / "examples/extraction/generated/packages.projection.json"
SIDECAR = ROOT / "examples/extraction/generated/packages.projection.json.meta.json"
TOON = ROOT / "examples/extraction/generated/packages.toon"


def _sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def test_extraction_catalog_projection_parity_and_sidecar() -> None:
    assert PROJECTION.is_file()
    assert SIDECAR.is_file()
    assert TOON.is_file()

    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    proj = json.loads(PROJECTION.read_text(encoding="utf-8"))
    meta = json.loads(SIDECAR.read_text(encoding="utf-8"))

    expected_ids = sorted(pkg["id"] for pkg in catalog["packages"])
    actual_ids = sorted(entry["id"] for entry in proj["entries"])
    assert actual_ids == expected_ids
    assert meta["entryCount"] == len(expected_ids)
    assert meta["artifactSha256"] == _sha256(PROJECTION)
    assert meta["specSha256"] == _sha256(SPEC)
    assert meta["extraArtifacts"][0]["artifactSha256"] == _sha256(TOON)


def _find_registry_src() -> Path | None:
    for parent in ROOT.parents:
        candidate = parent / "wellmanifest" / "registry" / "src"
        if candidate.is_dir():
            return candidate
    return None


def test_extraction_catalog_policy_dsl_check_when_compiler_available() -> None:
    registry_src = _find_registry_src()
    if registry_src is None:
        return
    env = dict(os.environ)
    env["PYTHONPATH"] = str(registry_src)
    res = subprocess.run(
        [sys.executable, "-m", "wellmanifest_registry.cli", "check", str(SPEC), "--root", str(ROOT)],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "REGISTRY-CHECK-PASS" in res.stdout
