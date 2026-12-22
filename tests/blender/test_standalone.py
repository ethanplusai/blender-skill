"""Exercise the installed Blender skill in isolation without accounts or model calls."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]


def test_marketplace_lists_only_the_bundled_skill():
    catalog = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
    plugins = {p["name"]: p["skills"] for p in catalog["plugins"]}
    assert plugins == {"blender": ["./skills/blender"]}
    assert len(catalog["plugins"]) == 1
    skills = list(ROOT.glob("skills/*/SKILL.md"))
    assert skills == [ROOT / "skills/blender/SKILL.md"]


@pytest.fixture
def installed(tmp_path):
    skill = shutil.copytree(ROOT / "skills/blender", tmp_path / "skills/blender",
                            ignore=shutil.ignore_patterns("__pycache__"))
    return skill / "scripts/image/generate.py"


@pytest.mark.parametrize("provider", ["codex", "local", "openai", "gemini", "replicate"])
def test_plan_still_without_sibling(installed, tmp_path, provider):
    out = tmp_path / "reference.png"
    run = subprocess.run([sys.executable, str(installed), "hotel at dawn", "--backend", provider,
                          "--size", "1600x900", "--out", str(out), "--dry-run"],
                         cwd=tmp_path, text=True, capture_output=True)
    assert run.returncode == 0, run.stderr
    assert "1600x900" in run.stdout and "hotel at dawn" in run.stdout
    assert not out.exists()


def test_reference_mode_needs_codex(installed, tmp_path):
    for backend, expected in (("auto", 0), ("codex", 0), ("local", 1)):
        run = subprocess.run([sys.executable, str(installed), "another angle", "--ref", "art.png",
                              "--backend", backend, "--size", "960x540", "--out", "second.png",
                              "--dry-run"], cwd=tmp_path, text=True, capture_output=True)
        assert run.returncode == expected, run.stderr
        if expected:
            assert "--ref" in run.stderr and "codex" in run.stderr
    assert not (tmp_path / "second.png").exists()
