"""Unit tests for the XML-parsed SVG asset validator, with no allowlist exemptions."""

from __future__ import annotations

from pathlib import Path

import pytest

from rh_pipeline.validate.svg import (
    DEFAULT_FONT_SIZE,
    MINIMUM_FONT_SIZE,
    SvgParseError,
    extract_svg_title,
    parse_svg,
    validate_svg_assets,
)

SVG_OPEN = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
FORMER_ALLOWLIST_KEYS = (
    "assets/stage06-comparison-operator-volume.svg",
    "assets/stage06-false-lifts-and-rank-one-blocks.svg",
    "assets/stage06-three-exchanges-and-gluing.svg",
    "assets/stage07-kummer-chart-defect-regimes.svg",
    "assets/stage07-main-summand-twisting-pipeline.svg",
    "assets/stage07-ribet-triangle-to-regular-family.svg",
)


def _document(body: str = "", *, title: str | None = "T", desc: str | None = "D") -> str:
    head = f"<title>{title}</title>" if title is not None else ""
    tail = f"<desc>{desc}</desc>" if desc is not None else ""
    return f"{SVG_OPEN}{head}{tail}{body}</svg>"


def _write(docs: Path, rel: str, text: str) -> Path:
    path = docs / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _findings(docs: Path) -> list[str]:
    return [finding.rule for finding in validate_svg_assets(docs)]


def test_parse_svg_reports_metadata_and_default_font_size(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    _write(docs, "assets/plain.svg", _document("<text>plain</text>"))

    findings = validate_svg_assets(docs)

    assert findings == ()
    document = parse_svg(_document("<text>plain</text>"))
    assert document.title == "T"
    assert document.description == "D"
    assert document.view_box == (0.0, 0.0, 100.0, 100.0)
    assert document.text_font_sizes == (("text", DEFAULT_FONT_SIZE),)


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        ('<text font-size="10">too small</text>', ("svg-font-size",)),
        ('<text font-size="10.5">at floor</text>', ()),
        ('<text style="font-size: 9px">inline style</text>', ("svg-font-size",)),
        ('<text font-size="12" style="font-size: 8px">style wins</text>', ("svg-font-size",)),
    ],
)
def test_inline_style_and_attribute_cascade(
    tmp_path: Path, body: str, expected: tuple[str, ...]
) -> None:
    docs = tmp_path / "docs"
    _write(docs, "assets/probe.svg", _document(body))
    assert tuple(_findings(docs)) == expected


def test_style_element_class_and_element_rules(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    style = (
        "<style>"
        ".label { font-size: 12px; }"
        ".tiny { font-size: 8px; }"
        "text { font-size: 11px; }"
        "</style>"
    )
    _write(
        docs,
        "assets/css-classes.svg",
        _document(style + '<text class="label">ok</text><text class="tiny">bad</text>'),
    )

    findings = validate_svg_assets(docs)

    assert [finding.rule for finding in findings] == ["svg-font-size"]
    assert findings[0].path == "assets/css-classes.svg"
    document = parse_svg(_document(style + "<text>element rule</text>"))
    assert document.text_font_sizes == (("text", 11.0),)


def test_group_inherited_font_size_and_tspan_override(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    _write(
        docs,
        "assets/inherited-small.svg",
        _document('<g font-size="9"><text>inherited</text></g>'),
    )
    _write(
        docs,
        "assets/inherited-style-small.svg",
        _document('<g style="font-size: 9.5px"><text>inherited</text></g>'),
    )
    _write(
        docs,
        "assets/tspan-small.svg",
        _document('<text font-size="12">base<tspan font-size="8">sub</tspan></text>'),
    )
    _write(
        docs,
        "assets/inherited-large.svg",
        _document('<g font-size="12"><text>large enough</text></g>'),
    )

    findings = validate_svg_assets(docs)

    assert [finding.path for finding in findings] == [
        "assets/inherited-small.svg",
        "assets/inherited-style-small.svg",
        "assets/tspan-small.svg",
    ]
    assert all(finding.rule == "svg-font-size" for finding in findings)


def test_missing_title_desc_viewbox_and_duplicate_ids(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    _write(
        docs,
        "assets/broken.svg",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 0 100">'
        '<g id="same"><text font-size="12">x</text></g>'
        '<g id="same"><text font-size="12">y</text></g></svg>',
    )

    findings = validate_svg_assets(docs)
    rules = [finding.rule for finding in findings]

    assert "svg-title" in rules
    assert "svg-desc" in rules
    assert "svg-viewbox" in rules
    assert "svg-duplicate-id" in rules


def test_invalid_xml_is_a_parse_finding(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    _write(docs, "assets/broken.svg", "<svg><title>x</title>")
    assert _findings(docs) == ["svg-parse"]
    with pytest.raises(SvgParseError):
        parse_svg("<svg>")
    assert extract_svg_title("<svg><title>no desc</title></svg>") == "no desc"
    assert extract_svg_title("not xml") is None


def test_former_allowlist_keys_are_strictly_enforced(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    tiny = _document('<text font-size="6.2">dense</text>')
    for key in FORMER_ALLOWLIST_KEYS:
        _write(docs, key, tiny)

    findings = validate_svg_assets(docs)

    assert [finding.path for finding in findings] == sorted(FORMER_ALLOWLIST_KEYS)
    assert all(finding.rule == "svg-font-size" for finding in findings)


def test_validator_exposes_no_allowlist_symbol() -> None:
    import rh_pipeline.validate.svg as module

    assert not hasattr(module, "SVG_ALLOWLIST")


def test_nested_paths_are_checked_without_exemption(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    tiny = _document('<text font-size="6.2">dense</text>')
    _write(docs, "assets/passing.svg", _document('<text font-size="12">readable</text>'))
    _write(docs, "assets/nested/stage06-comparison-operator-volume.svg", tiny)

    findings = validate_svg_assets(docs)

    assert [finding.path for finding in findings] == [
        "assets/nested/stage06-comparison-operator-volume.svg"
    ]
    assert findings[0].rule == "svg-font-size"


def test_style_element_applies_in_un_namespaced_svg(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    _write(
        docs,
        "assets/un-namespaced.svg",
        '<svg viewBox="0 0 100 100">'
        "<title>T</title><desc>D</desc>"
        "<style>.tiny { font-size: 7px; }</style>"
        '<text class="tiny">tiny</text></svg>',
    )

    assert _findings(docs) == ["svg-font-size"]


def test_compound_element_class_selector(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    style = "<style>text.tiny { font-size: 7px; }text { font-size: 12px; }</style>"
    _write(
        docs,
        "assets/compound.svg",
        _document(style + '<text class="tiny">tiny</text><text>element</text>'),
    )

    findings = validate_svg_assets(docs)

    assert [finding.rule for finding in findings] == ["svg-font-size"]
    document = parse_svg(_document(style + '<text class="tiny">tiny</text>'))
    assert document.text_font_sizes == (("text", 7.0),)


def test_missing_assets_and_empty_tree_yield_no_findings(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    _write(docs, "assets/sample.svg", _document('<text font-size="12">ok</text>'))
    assert validate_svg_assets(docs) == ()
    assert validate_svg_assets(tmp_path / "absent") == ()


def test_floor_constant_matches_requirement() -> None:
    assert MINIMUM_FONT_SIZE == 10.5
    assert DEFAULT_FONT_SIZE == 16.0
