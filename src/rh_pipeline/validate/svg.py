"""XML-parsed SVG asset gate: viewBox, title/desc, unique ids, and authored font size."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from rh_pipeline.models.validation import ValidationFinding, sort_findings

__all__ = [
    "DEFAULT_FONT_SIZE",
    "MINIMUM_FONT_SIZE",
    "SVG_ALLOWLIST",
    "SvgDocument",
    "SvgParseError",
    "extract_svg_title",
    "validate_svg_assets",
]

SVG_NAMESPACE = "http://www.w3.org/2000/svg"
MINIMUM_FONT_SIZE = 10.5

# Browser default applied when no font-size is authored anywhere in the SVG cascade.
DEFAULT_FONT_SIZE = 16.0

# The flagship asset is present only in the full memory corpus; synthetic fixtures that
# exercise the conditional landing embed carry it together with the allowlist baseline.
_LIVE_CORPUS_MARKER = "assets/proof-architecture-8-pillars.svg"

# Temporary baseline: dense Stage 03-05 and Stage 06-07 figures still below the authored
# 10.5px floor. Matched by exact `assets/<filename>.svg` key, never by basename. Remove each
# entry when its figure is redrawn; a passing entry is a hard stale finding.
SVG_ALLOWLIST: frozenset[str] = frozenset(
    {
        "assets/stage03-four-case-divisibility-and-hecke-colength.svg",
        "assets/stage03-seesaw-double-chain.svg",
        "assets/stage03-size-level-cancellation.svg",
        "assets/stage04-second-moment-spreading-funnel.svg",
        "assets/stage04-sieve-vs-link-lattice-split.svg",
        "assets/stage04-unfolding-block-anatomy.svg",
        "assets/stage05-exchange-and-one-square.svg",
        "assets/stage05-theorem-c-blueprint.svg",
        "assets/stage05-triangle-and-two-grid-turns.svg",
        "assets/stage06-comparison-operator-volume.svg",
        "assets/stage06-false-lifts-and-rank-one-blocks.svg",
        "assets/stage06-three-exchanges-and-gluing.svg",
        "assets/stage07-kummer-chart-defect-regimes.svg",
        "assets/stage07-main-summand-twisting-pipeline.svg",
        "assets/stage07-ribet-triangle-to-regular-family.svg",
    }
)

_STYLE_BLOCK_RE = re.compile(r"([^{}]+)\{([^{}]*)\}")
_CSS_FONT_SIZE_RE = re.compile(r"font-size\s*:\s*([0-9]*\.?[0-9]+)\s*(?:px)?\b")
_PLAIN_SIZE_RE = re.compile(r"([0-9]*\.?[0-9]+)\s*(?:px)?")
_CLASS_SELECTOR_RE = re.compile(r"[A-Za-z0-9_-]+")
_ELEMENT_SELECTOR_RE = re.compile(r"[A-Za-z][A-Za-z0-9]*")
_COMPOUND_SELECTOR_RE = re.compile(r"[A-Za-z][A-Za-z0-9]*\.[A-Za-z0-9_-]+")
_CSS_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)


class SvgParseError(ValueError):
    """Raised when an SVG asset is not well-formed XML with an `<svg>` root."""


@dataclass(frozen=True, slots=True)
class SvgDocument:
    """Parsed SVG metadata required by the quality gate and the site renderer."""

    title: str
    description: str
    view_box: tuple[float, float, float, float] | None
    ids: tuple[str, ...]
    text_font_sizes: tuple[tuple[str, float], ...]

    def minimum_font_size(self) -> float | None:
        """Return the smallest effective authored font-size, or `None` when no text exists."""
        return min((size for _, size in self.text_font_sizes), default=None)


@dataclass(frozen=True, slots=True)
class _CssRule:
    selector_kind: str
    selector_name: str
    font_size: float


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _parse_size(raw: str | None) -> float | None:
    if raw is None:
        return None
    match = _PLAIN_SIZE_RE.fullmatch(raw.strip())
    return float(match.group(1)) if match is not None else None


def _parse_view_box(raw: str | None) -> tuple[float, float, float, float] | None:
    if raw is None:
        return None
    parts = raw.replace(",", " ").split()
    if len(parts) != 4:
        return None
    try:
        x, y, width, height = (float(part) for part in parts)
    except ValueError:
        return None
    values = (x, y, width, height)
    if any(value != value or value in (float("inf"), float("-inf")) for value in values):
        return None
    if values[2] <= 0 or values[3] <= 0:
        return None
    return values


def _collect_css_rules(root: ET.Element) -> tuple[_CssRule, ...]:
    rules: list[_CssRule] = []
    for style in root.iter():
        if _local_name(style.tag) != "style":
            continue
        css = _CSS_COMMENT_RE.sub("", "".join(style.itertext()))
        for selectors, body in _STYLE_BLOCK_RE.findall(css):
            size_match = _CSS_FONT_SIZE_RE.search(body)
            if size_match is None:
                continue
            size = float(size_match.group(1))
            for raw_selector in selectors.split(","):
                selector = raw_selector.strip()
                if selector.startswith(".") and _CLASS_SELECTOR_RE.fullmatch(selector[1:]):
                    rules.append(_CssRule("class", selector[1:], size))
                elif _COMPOUND_SELECTOR_RE.fullmatch(selector):
                    rules.append(_CssRule("element-class", selector, size))
                elif _ELEMENT_SELECTOR_RE.fullmatch(selector):
                    rules.append(_CssRule("element", selector, size))
    return tuple(rules)


def _inline_style_font_size(element: ET.Element) -> float | None:
    match = _CSS_FONT_SIZE_RE.search(element.get("style", ""))
    return float(match.group(1)) if match is not None else None


def _css_font_size(element: ET.Element, rules: tuple[_CssRule, ...]) -> float | None:
    tag = _local_name(element.tag)
    classes = set(element.get("class", "").split())
    class_size: float | None = None
    element_size: float | None = None
    for rule in rules:
        if rule.selector_kind == "class" and rule.selector_name in classes:
            class_size = rule.font_size
        elif rule.selector_kind == "element-class":
            rule_tag, rule_class = rule.selector_name.split(".", 1)
            if rule_tag == tag and rule_class in classes:
                class_size = rule.font_size
        elif rule.selector_kind == "element" and rule.selector_name == tag:
            element_size = rule.font_size
    return class_size if class_size is not None else element_size


def _resolve_text_sizes(root: ET.Element) -> tuple[tuple[str, float], ...]:
    rules = _collect_css_rules(root)
    sizes: list[tuple[str, float]] = []

    def visit(element: ET.Element, inherited: float | None) -> None:
        tag = _local_name(element.tag)
        resolved = _inline_style_font_size(element)
        if resolved is None:
            resolved = _parse_size(element.get("font-size"))
        if resolved is None:
            resolved = _css_font_size(element, rules)
        if resolved is None:
            resolved = inherited
        if tag in {"text", "tspan"}:
            sizes.append((tag, DEFAULT_FONT_SIZE if resolved is None else resolved))
        for child in element:
            visit(child, resolved)

    visit(root, None)
    return tuple(sizes)


def _title_or_desc(root: ET.Element, name: str) -> str:
    for child in root:
        if _local_name(child.tag) == name:
            return "".join(child.itertext()).strip()
    return ""


def parse_svg(text: str) -> SvgDocument:
    """Parse SVG metadata and every effective `<text>`/`<tspan>` font-size."""
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise SvgParseError(f"invalid XML: {exc}") from exc
    if _local_name(root.tag) != "svg":
        raise SvgParseError("root element is not <svg>")
    ids = tuple(
        element.attrib["id"] for element in root.iter() if element.attrib.get("id") is not None
    )
    return SvgDocument(
        title=_title_or_desc(root, "title"),
        description=_title_or_desc(root, "desc"),
        view_box=_parse_view_box(root.get("viewBox")),
        ids=ids,
        text_font_sizes=_resolve_text_sizes(root),
    )


def extract_svg_title(text: str) -> str | None:
    """Return the first non-empty `<title>` text, or `None` when absent or unparseable."""
    try:
        title = parse_svg(text).title
    except SvgParseError:
        return None
    return title or None


def _document_findings(rel_path: str, document: SvgDocument) -> list[ValidationFinding]:
    findings: list[ValidationFinding] = []
    if document.view_box is None:
        findings.append(
            ValidationFinding(
                "svg-viewbox",
                rel_path,
                0,
                "missing valid viewBox (need 4 finite numbers with positive width and height)",
            )
        )
    if not document.title:
        findings.append(ValidationFinding("svg-title", rel_path, 0, "missing non-empty <title>"))
    if not document.description:
        findings.append(ValidationFinding("svg-desc", rel_path, 0, "missing non-empty <desc>"))
    seen: set[str] = set()
    for element_id in document.ids:
        if element_id in seen:
            findings.append(
                ValidationFinding("svg-duplicate-id", rel_path, 0, f"duplicate id {element_id!r}")
            )
        seen.add(element_id)
    return findings


def _stale_allowlist_findings(present: set[str]) -> list[ValidationFinding]:
    findings: list[ValidationFinding] = []
    # A synthetic fixture without the full corpus cannot judge entries it never carried;
    # a live corpus carrying the flagship makes every missing allowlist key stale.
    live_corpus = _LIVE_CORPUS_MARKER in present
    if live_corpus:
        for key in sorted(SVG_ALLOWLIST - present):
            findings.append(
                ValidationFinding(
                    "svg-allowlist-stale",
                    key,
                    0,
                    "allowlisted asset is missing from docs/assets/",
                )
            )
    return findings


def validate_svg_assets(docs_root: Path) -> tuple[ValidationFinding, ...]:
    """Validate every `docs/assets/**/*.svg` file and enforce the temporary allowlist."""
    assets_dir = docs_root / "assets"
    if not assets_dir.is_dir():
        return ()
    findings: list[ValidationFinding] = []
    present: set[str] = set()
    for path in sorted(assets_dir.rglob("*.svg")):
        rel_path = path.relative_to(docs_root).as_posix()
        present.add(rel_path)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            findings.append(
                ValidationFinding("svg-read", rel_path, 0, f"unable to read SVG: {exc}")
            )
            continue
        try:
            document = parse_svg(text)
        except SvgParseError as exc:
            findings.append(ValidationFinding("svg-parse", rel_path, 0, str(exc)))
            continue
        findings.extend(_document_findings(rel_path, document))
        minimum = document.minimum_font_size()
        if minimum is None:
            continue
        if rel_path in SVG_ALLOWLIST:
            if minimum >= MINIMUM_FONT_SIZE:
                findings.append(
                    ValidationFinding(
                        "svg-allowlist-stale",
                        rel_path,
                        0,
                        f"allowlisted asset now meets the {MINIMUM_FONT_SIZE:g}px floor; "
                        "remove it from the temporary allowlist",
                    )
                )
        elif minimum < MINIMUM_FONT_SIZE:
            findings.append(
                ValidationFinding(
                    "svg-font-size",
                    rel_path,
                    0,
                    f"minimum authored text font-size {minimum:g}px is below "
                    f"{MINIMUM_FONT_SIZE:g}px",
                )
            )
    findings.extend(_stale_allowlist_findings(present))
    return sort_findings(findings)
