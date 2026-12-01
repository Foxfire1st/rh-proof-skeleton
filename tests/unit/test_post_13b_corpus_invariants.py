"""Regression tests for live explainer-corpus invariants.

These lock in the invariants the paired memory corpus must preserve:

* the live memory corpus passes the full ``rh-validate`` memory checks
  (zero ``$``-in-attribute violations, zero term/alias collisions, zero
  jargon-before-reveal findings);
* Stages 05-07 thread the thesis spine (``riemann-hypothesis``,
  ``critical-line``, ``dirichlet-l-function``);
* the Stage 05-07 Level-1 ledgers keep their exact quantitative tokens;
* the VitePress sidebar stays aligned with the final card corpus.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

import pytest

from rh_pipeline.cli.validate import run_memory_checks

REPO_ROOT = Path(__file__).resolve().parents[2]
VITEPRESS_CONFIG = REPO_ROOT / "site" / "docs" / ".vitepress" / "config.mts"

STAGE_BLOCK = ("05_determinant", "06_one_lift", "07_congruences")
THESIS_ANCHORS = ("riemann-hypothesis", "critical-line", "dirichlet-l-function")

_CONCEPT_DIRECTIVE_RE = re.compile(r"\{\{concept:([a-z0-9-]+)\|")
_CONCEPT_LINK_RE = re.compile(r"link:\s*['\"]/concepts/([a-z0-9-]+)['\"]")


def _resolve_live_memory_root() -> Path | None:
    """Locate the paired memory worktree (``RH_MEMORY_ROOT`` or sibling ``memory-*``)."""
    env_root = os.environ.get("RH_MEMORY_ROOT", "").strip()
    if env_root:
        candidate = Path(env_root).expanduser().resolve()
        if (candidate / "docs" / "concepts").is_dir():
            return candidate
        return None

    for sibling in sorted(REPO_ROOT.parent.glob("memory-*")):
        if (sibling / "docs" / "concepts").is_dir():
            return sibling
    return None


def _live_memory_root() -> Path:
    memory_root = _resolve_live_memory_root()
    if memory_root is None:
        pytest.skip("live memory corpus unavailable (RH_MEMORY_ROOT unset and no sibling memory-*)")
    return memory_root


def _stage_pages(memory_root: Path, stage: str) -> list[Path]:
    pages = sorted((memory_root / "docs" / "stages" / stage).glob("*.md"))
    assert pages, f"expected stage pages under docs/stages/{stage}"
    return pages


def _revealed_concepts(pages: list[Path]) -> set[str]:
    revealed: set[str] = set()
    for page in pages:
        revealed.update(_CONCEPT_DIRECTIVE_RE.findall(page.read_text(encoding="utf-8")))
    return revealed


def test_live_corpus_passes_full_validate_memory_checks() -> None:
    memory_root = _live_memory_root()

    findings = run_memory_checks(REPO_ROOT, memory_root)

    assert findings == (), "live corpus validation failed:\n" + "\n".join(
        finding.format() for finding in findings
    )


def test_stage_05_07_threads_the_thesis_spine() -> None:
    memory_root = _live_memory_root()

    block_revealed: set[str] = set()
    for stage in STAGE_BLOCK:
        revealed = _revealed_concepts(_stage_pages(memory_root, stage))
        block_revealed |= revealed
        anchors = sorted(revealed & set(THESIS_ANCHORS))
        assert len(anchors) >= 2, (
            f"stage {stage} must link back to at least two thesis anchors "
            f"{list(THESIS_ANCHORS)}, found {anchors}"
        )

    assert set(THESIS_ANCHORS) <= block_revealed, (
        "Stages 05-07 must collectively reveal every thesis anchor; missing "
        f"{sorted(set(THESIS_ANCHORS) - block_revealed)}"
    )


def test_stage_05_07_level1_ledgers_keep_exact_quantitative_tokens() -> None:
    memory_root = _live_memory_root()

    stage_05 = "\n".join(
        page.read_text(encoding="utf-8") for page in _stage_pages(memory_root, "05_determinant")
    )
    stage_06 = "\n".join(
        page.read_text(encoding="utf-8") for page in _stage_pages(memory_root, "06_one_lift")
    )
    stage_07 = "\n".join(
        page.read_text(encoding="utf-8") for page in _stage_pages(memory_root, "07_congruences")
    )

    for token in ("2 x_1^2 b^2", "4d/b^2", "\\le\\; d b", "8 x_1^2 d"):
        assert token in stage_05, f"Stage 05 completion-cost ledger lost token {token!r}"

    for token in (
        "k = r + 1 - m",
        "D.\\mathrm{directionAmount}",
        "6\\,\\mathrm{denominatorBudget}",
    ):
        assert token in stage_06, f"Stage 06 idle-direction ledger lost token {token!r}"

    for token in ("h_2^{22}", "evenClasses", "\\ell^\\nu"):
        assert token in stage_07, f"Stage 07 Vandiver box lost token {token!r}"


def test_vitepress_sidebar_matches_final_card_corpus() -> None:
    memory_root = _live_memory_root()

    corpus_slugs = {path.stem for path in (memory_root / "docs" / "concepts").glob("*.md")}
    sidebar_slugs = set(_CONCEPT_LINK_RE.findall(VITEPRESS_CONFIG.read_text(encoding="utf-8")))

    assert sidebar_slugs == corpus_slugs, (
        "VitePress sidebar concept links differ from docs/concepts/*.md: "
        f"missing_in_sidebar={sorted(corpus_slugs - sidebar_slugs)}, "
        f"extra_in_sidebar={sorted(sidebar_slugs - corpus_slugs)}"
    )
