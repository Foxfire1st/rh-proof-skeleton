"""Regression tests for Concept Card corpus collisions and VitePress sidebar alignment."""

from __future__ import annotations

import os
import re
from pathlib import Path

import pytest

from rh_pipeline.validate.concepts import validate_concept_corpus

REPO_ROOT = Path(__file__).resolve().parents[2]
SKELETON_ROOT = REPO_ROOT / "skeleton"
VITEPRESS_CONFIG = REPO_ROOT / "site" / "docs" / ".vitepress" / "config.mts"

_CONCEPT_LINK_RE = re.compile(r"link:\s*['\"]/concepts/([a-z0-9-]+)['\"]")


def _extract_sidebar_concept_slugs(config_text: str) -> list[str]:
    """Return every `/concepts/<slug>` sidebar link in `config.mts` in file order."""
    return _CONCEPT_LINK_RE.findall(config_text)


def _resolve_live_memory_root() -> Path | None:
    """Locate the paired memory worktree when available (via env or sibling enclosure dir)."""
    env_root = os.environ.get("RH_MEMORY_ROOT", "").strip()
    if env_root:
        candidate = Path(env_root).expanduser().resolve()
        if (candidate / "docs" / "concepts").is_dir():
            return candidate
        return None

    parent = REPO_ROOT.parent
    for sibling in sorted(parent.glob("memory-*")):
        if (sibling / "docs" / "concepts").is_dir():
            return sibling
    return None


def _write_minimal_card(
    docs_root: Path,
    *,
    slug: str,
    term: str,
    aliases: tuple[str, ...] = (),
) -> Path:
    alias_lines = ""
    if aliases:
        rendered = ", ".join(f'"{alias}"' for alias in aliases)
        alias_lines = f"aliases: [{rendered}]\n"
    text = (
        "---\n"
        f"slug: {slug}\n"
        f"term: {term}\n"
        f"{alias_lines}"
        "inline_glimpse: Short plain-English explanation of the concept.\n"
        "where_analogy_breaks: The toy picture omits finer analytic hypotheses.\n"
        "sources:\n"
        "  - title: Standard Reference\n"
        "    citation: Chapter 1\n"
        "    kind: book\n"
        "---\n\n"
        "Card body explanation.\n"
    )
    path = docs_root / "concepts" / f"{slug}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_vitepress_config_uses_path_keyed_multi_sidebar() -> None:
    config_text = VITEPRESS_CONFIG.read_text(encoding="utf-8")

    assert "sidebar: {" in config_text
    for key in ("'/stages/':", "'/concepts/':", "'/':"):
        assert key in config_text
    assert config_text.count("collapsed: true") == 16
    slugs = _extract_sidebar_concept_slugs(config_text)
    assert len(slugs) == len(set(slugs)), "concept sidebar links must be unique across sidebars"
    assert "riemann-hypothesis" in slugs


def test_vitepress_sidebar_concept_links_unique_and_include_new_cards() -> None:
    config_text = VITEPRESS_CONFIG.read_text(encoding="utf-8")
    slugs = _extract_sidebar_concept_slugs(config_text)

    assert slugs, "expected at least one /concepts/<slug> link in VitePress config.mts"
    assert len(slugs) == len(set(slugs)), (
        f"duplicate /concepts/<slug> links in config.mts: "
        f"{sorted(slug for slug in set(slugs) if slugs.count(slug) > 1)}"
    )
    assert "riemann-hypothesis" in slugs
    assert "poincare-map" in slugs


def test_validate_concept_corpus_flags_alias_and_term_collisions(tmp_path: Path) -> None:
    docs_root = tmp_path / "docs"
    _write_minimal_card(
        docs_root,
        slug="alpha-card",
        term="Alpha Concept",
        aliases=("Shared Alias",),
    )
    _write_minimal_card(
        docs_root,
        slug="beta-card",
        term="Shared Alias",
    )

    _, findings = validate_concept_corpus(docs_root, skeleton_root=SKELETON_ROOT)
    collision_findings = [f for f in findings if f.rule == "concept-term-collision"]
    assert collision_findings, "expected at least one concept-term-collision finding"
    assert any("'shared alias'" in f.message.lower() for f in collision_findings)
    assert all(f.path == "concepts/beta-card.md" for f in collision_findings)


def test_validate_concept_corpus_passes_clean_non_colliding_fixture(tmp_path: Path) -> None:
    docs_root = tmp_path / "docs"
    _write_minimal_card(
        docs_root,
        slug="alpha-card",
        term="Alpha Concept",
        aliases=("Alpha Alias",),
    )
    _write_minimal_card(
        docs_root,
        slug="beta-card",
        term="Beta Concept",
        aliases=("Beta Alias",),
    )

    cards, findings = validate_concept_corpus(docs_root, skeleton_root=SKELETON_ROOT)
    assert set(cards) == {"alpha-card", "beta-card"}
    assert findings == ()


def test_live_concept_corpus_has_zero_collisions_and_matches_vitepress_sidebar() -> None:
    memory_root = _resolve_live_memory_root()
    if memory_root is None:
        pytest.skip("live memory corpus unavailable (RH_MEMORY_ROOT unset and no sibling memory-*)")

    docs_root = memory_root / "docs"
    cards, findings = validate_concept_corpus(docs_root, skeleton_root=SKELETON_ROOT)

    collision_findings = [f for f in findings if f.rule == "concept-term-collision"]
    assert collision_findings == [], "concept term/alias collisions found:\n" + "\n".join(
        f.format() for f in collision_findings
    )
    assert findings == (), "concept corpus validation failed:\n" + "\n".join(
        f.format() for f in findings
    )

    corpus_slugs = set(cards)
    sidebar_slugs = set(_extract_sidebar_concept_slugs(VITEPRESS_CONFIG.read_text("utf-8")))
    assert sidebar_slugs == corpus_slugs, (
        f"VitePress sidebar concept links differ from docs/concepts/*.md: "
        f"missing_in_sidebar={sorted(corpus_slugs - sidebar_slugs)}, "
        f"extra_in_sidebar={sorted(sidebar_slugs - corpus_slugs)}"
    )
