---
name: RH Proof Explainer
description: Concept-first, multi-level explainer of the Lean 4 formal Riemann Hypothesis proof.
colors:
  canvas: "#faf9f5"
  surface: "#ffffff"
  subtle: "#f3f1eb"
  border: "#d8d3c8"
  border-subtle: "#e6e1d6"
  ink: "#161b22"
  ink-soft: "#3f4a56"
  accent: "#1d4ed8"
  accent-link: "#1e40af"
  accent-deep: "#1e3a8a"
  reveal-bg: "#edf4ff"
  audit-bg: "#fef6e4"
  audit-ink: "#78350f"
  audit-ok-bg: "#ecfdf5"
  audit-ok-ink: "#064e3b"
  analogy-bg: "#fff5f0"
  analogy-accent: "#9a3412"
typography:
  display:
    fontFamily: "Georgia, Cambria, 'Times New Roman', Times, serif"
    fontWeight: 700
    lineHeight: 1.25
    letterSpacing: "-0.01em"
  body:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.72
  label:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 700
    letterSpacing: "0.03em"
  mono:
    fontFamily: "ui-monospace, 'SFMono-Regular', Menlo, Monaco, Consolas, 'Liberation Mono', monospace"
    fontSize: "0.9rem"
rounded:
  sm: "4px"
  md: "6px"
  lg: "8px"
  pill: "999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "40px"
components:
  callout:
    backgroundColor: "{colors.analogy-bg}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "16px 19px"
  lean-card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "14px 17px"
  glossary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "20px 22px"
  hover-card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.md}"
    padding: "14px 15px"
    width: "22rem"
  banner:
    backgroundColor: "{colors.audit-bg}"
    textColor: "{colors.audit-ink}"
    rounded: "{rounded.md}"
    padding: "15px 18px"
---

# Design System: RH Proof Explainer

## Overview

**Creative North Star: "The Archival Monograph"**

The site reads like a carefully typeset mathematics monograph opened on archival paper:
warm off-white canvas, ink-dark serif headings, a single cobalt accent for live links and
reveals, and restrained tinting for audit and analogy states. Density is high but ordered —
every page is an essay first and an interface second.

The visual identity is calm and academic, never marketing. Colour never carries meaning
alone: verification banners, badges, and diagram states pair hue with explicit labels,
borders, or glyphs. Every explanation stays readable in static HTML before JavaScript runs,
and print stacks all three zoom levels visibly.

**Key Characteristics:**
- Warm archival-paper canvas with white reading surfaces.
- Serif headings over a neutral sans body; monospace for Lean identifiers.
- One cobalt accent family; amber and terracotta reserved for audit and analogy semantics.
- Quiet 1px borders and soft elevation, no gradients, no glow, no decorative motion.

## Colors

A warm neutral paper palette (off-white, bone, ink) with a single cobalt accent and two
semantic warm tints.

### Primary
- **Cobalt Ink** (#1e40af): links, inline reveal terms, Lean declaration links, active sidebar states.
- **Cobalt Signal** (#1d4ed8): focus rings and interactive emphasis.
- **Cobalt Deep** (#1e3a8a): hover/active link states and code emphasis.

### Neutral
- **Archival Paper** (#faf9f5): page canvas.
- **Reading Surface** (#ffffff): cards, figures, popovers, glossary.
- **Bone** (#f3f1eb): subtle section fills and inset chips.
- **Rule** (#d8d3c8): card and table borders.
- **Hairline** (#e6e1d6): dividers and internal seams.
- **Ink** (#161b22): primary prose and headings.
- **Soft Ink** (#3f4a56): secondary prose, captions, and diagram labels.

### Named Rules

**The Single Accent Rule.** Cobalt marks interaction and reveal; it never fills large
surfaces or decorates headings. Warm amber (#fef6e4 / #78350f) and emerald (#ecfdf5 /
#064e3b) belong to audit states, terracotta (#fff5f0 / #9a3412) to "where this analogy
breaks" callouts.

## Typography

**Display Font:** Georgia (with Cambria, Times New Roman, serif)
**Body Font:** system sans stack (Segoe UI / Roboto / Helvetica Neue / Arial)
**Mono Font:** ui-monospace (SFMono-Regular / Menlo / Consolas)

**Character:** A scholarly pairing — serif headings give the essay its monograph voice,
while the neutral sans keeps long mathematical prose and navigation steady at every width.

### Hierarchy
- **Display** (700, 1.6–2rem, 1.25): page titles and section headings inside `.vp-doc`.
- **Body** (400, 16px, 1.72, max 64ch): explainer prose, list items, table cells.
- **Label** (700, 0.72em–0.76rem, uppercase): badges, banner facts, eyebrow text.
- **Mono** (400–700, 0.9rem): Lean identifiers, file names, formulas where fixed width aids alignment.

## Layout

VitePress supplies the shell: a persistent left sidebar (272px) and a content column with a
secondary outline. Prose is capped at a 64ch measure, tightened to 50ch for source-list
items that interleave smaller inline code; tables, code blocks, and MathJax
displays scroll horizontally inside their own wrappers so the page never overflows.
VitePress collapses the sidebar into its drawer at 960px; at 640px and below popovers
become fixed bottom sheets and verification facts stack to one column.

## Elevation & Depth

Flat by default. Depth appears only where an element floats above the reading plane:
hover cards use one soft shadow (`0 8px 24px rgba(22, 27, 34, 0.12)`), the active zoom tab
uses a hairline shadow, and everything else relies on 1px borders and tinted fills.

## Shapes

Small radii keep the academic tone: 4px on chips, inline reveals, close controls, and
status badges; 6px on cards and callouts; 8px on figures and minimaps. Pill radii are
reserved for the circular ConceptHover question trigger. Thick one-sided accent bars are
not used; emphasis comes from the accent's text weight and tinted backgrounds.

## Components

- **VerificationBanner:** tinted audit panel with badge, facts grid, and provenance links; amber for unverified and emerald for verified.
- **ConceptReveal:** inline tinted span with eyebrow label and underlined term; readable without JavaScript.
- **ConceptHover:** dotted-underline link plus a circular `?` trigger; the recall card carries a glimpse, an optional SVG preview with meaningful alt text, and a full-page link.
- **ZoomTabs:** three-level reading tabs with a static script-off nav; panels keep all prose in HTML.
- **Lean declaration card:** bordered white card with verbatim Lean and an upstream GitHub line link.
- **Stage minimap:** inline SVG dependency graph inside a scrollable figure, backed by an ordered text list.
- **Page glossary:** static definition list at page foot for script-off and print readers.

## Do's and Don'ts

- **Do** keep body text at ≥7:1 contrast and labels at ≥4.5:1 against their surface.
- **Do** pair every status colour with a text label or glyph.
- **Do** keep math, tables, and wide diagrams inside their own horizontal scroll wrappers.
- **Don't** introduce gradients, glow shadows, decorative animation, or dark-dashboard styling.
- **Don't** let colour alone distinguish split / inert / ramified or verified / unverified states.
- **Don't** widen the prose measure past 64ch (50ch for code-heavy source items) or shrink diagram text below 10.5 authored px.
