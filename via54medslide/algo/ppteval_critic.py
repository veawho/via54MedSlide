"""Deterministic PPTEval 3-axis slide quality critic (Content / Design / Coherence).

Pure Python, zero external ML dependencies. Frozen scoring weights ensure
regression-safe evaluation alongside via54MedSlide's AABB visual linter.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Sequence


@dataclass(frozen=True)
class PPTEvalReport:
    """Deterministic 0-100 score across Content, Design, and Coherence."""

    content: float
    design: float
    coherence: float
    overall: float
    findings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "content": round(self.content, 2),
            "design": round(self.design, 2),
            "coherence": round(self.coherence, 2),
            "overall": round(self.overall, 2),
            "findings": list(self.findings),
        }


def _clamp(val: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, val))


def evaluate_deck(
    slides: Sequence[Dict[str, Any]],
    outline_titles: Sequence[str] | None = None,
) -> PPTEvalReport:
    """Score a deck deterministically on Content, Design, and Coherence.

    Expected optional slide keys:
      - title (str)
      - body (str)
      - citations (list[str])
      - requires_citation (bool, default True for content slides)
      - overlaps (int, AABB collision count)
      - margin_violations (int)
      - overflows (int)
    """
    if not slides:
        return PPTEvalReport(0.0, 0.0, 0.0, 0.0, ["deck is empty"])

    findings: List[str] = []
    n = len(slides)

    # 1. Content axis: citation coverage & density balance
    citable = [s for s in slides if s.get("requires_citation", True)]
    cited = [s for s in citable if s.get("citations")]
    citation_ratio = (len(cited) / len(citable)) if citable else 1.0
    content_score = citation_ratio * 100.0
    if citable and len(cited) < len(citable):
        findings.append(f"content: {len(citable) - len(cited)} citable slide(s) missing citations")

    # Penalize overly dense (>180 words/chars proxy) or empty body slides
    for idx, s in enumerate(slides, 1):
        body = str(s.get("body", "")).strip()
        if s.get("requires_citation", True) and len(body) == 0:
            content_score -= 10.0
            findings.append(f"content: slide {idx} has empty body")
        elif len(body) > 900:
            content_score -= 5.0
            findings.append(f"content: slide {idx} exceeds 900-char density budget")
    content_score = _clamp(content_score)

    # 2. Design axis: AABB overlaps, margin violations, overflows
    overlaps = sum(int(s.get("overlaps", 0)) for s in slides)
    margins = sum(int(s.get("margin_violations", 0)) for s in slides)
    overflows = sum(int(s.get("overflows", 0)) for s in slides)
    design_score = 100.0 - (overlaps * 20.0) - (margins * 8.0) - (overflows * 12.0)
    if overlaps:
        findings.append(f"design: {overlaps} AABB overlap(s) detected")
    if margins:
        findings.append(f"design: {margins} margin violation(s) detected")
    if overflows:
        findings.append(f"design: {overflows} text overflow(s) detected")
    design_score = _clamp(design_score)

    # 3. Coherence axis: title presence & outline traceability
    titled = sum(1 for s in slides if str(s.get("title", "")).strip())
    coherence_score = (titled / n) * 100.0
    if outline_titles:
        expected = [t.strip().lower() for t in outline_titles if t.strip()]
        actual = {str(s.get("title", "")).strip().lower() for s in slides}
        matched = sum(1 for t in expected if t in actual)
        trace_ratio = (matched / len(expected)) if expected else 1.0
        coherence_score = 0.4 * coherence_score + 0.6 * (trace_ratio * 100.0)
        if matched < len(expected):
            findings.append(f"coherence: {len(expected) - matched} outline section(s) untraced")
    coherence_score = _clamp(coherence_score)

    # Frozen weights: Content 0.40, Design 0.35, Coherence 0.25
    overall = _clamp(0.40 * content_score + 0.35 * design_score + 0.25 * coherence_score)
    return PPTEvalReport(content_score, design_score, coherence_score, overall, findings)
