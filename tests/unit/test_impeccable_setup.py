"""Regression tests for the committed Impeccable Read-mode design-system artifacts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import cast

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_impeccable_config_and_design_md_are_committed() -> None:
    config = REPO_ROOT / ".impeccable" / "config.json"
    design = REPO_ROOT / "DESIGN.md"
    assert config.is_file()
    assert design.is_file()

    parsed = cast(dict[str, object], json.loads(config.read_text(encoding="utf-8")))
    hook = parsed.get("hook")
    assert isinstance(hook, dict)
    assert cast(dict[str, object], hook).get("enabled") is True

    design_text = design.read_text(encoding="utf-8")
    assert design_text.startswith("---\n")
    assert "name: RH Proof Explainer" in design_text
    assert "## Overview" in design_text
    assert "## Do's and Don'ts" in design_text
    assert "--rh" not in design_text  # DESIGN.md carries resolved values, not CSS variable names


def test_gitignore_excludes_local_impeccable_state_but_not_shared_config() -> None:
    ignored = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert ".impeccable/config.local.json" in ignored
    assert ".impeccable/hook.cache.json" in ignored
    assert ".impeccable/config.json" not in ignored


def test_design_md_matches_theme_measure_breakpoint_and_label_scale() -> None:
    design = (REPO_ROOT / "DESIGN.md").read_text(encoding="utf-8")
    tokens = (REPO_ROOT / "site/docs/.vitepress/theme/tokens.css").read_text(encoding="utf-8")

    assert "max 64ch" in design
    assert "50ch" in design
    assert "max-width: 64ch" in tokens
    assert "VitePress collapses the sidebar into its drawer at 960px" in design
    assert "0.72em" in design and "0.76rem" in design
    assert "999px" in design and "ConceptHover question trigger" in design
